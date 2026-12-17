# Ограничение root-доступа со стороны провайдера (2026-12-17)

Задача: по возможности запретить провайдеру root-доступ к VDS `[ДАННЫЕ УДАЛЕНЫ]`.
Все изменения выполнены из-под root по SSH; доступ по новому SSH-ключу проверен. Пароли, приватный ключ и IP VDS в репозиторий не записаны.

> Ниже — воспроизводимый ранбук. Все секреты передаются через переменные окружения/`stdin` и не попадают в репозиторий и историю команд. Значения переменных `VDS_HOST`, `SSH_KEY`, `NEW_ROOT_PASS`, `GRUB_PASS` задаются вне репозитория.

## 0. Подготовка и принципы безопасности

1. Подключение к VDS — через SSH (в изолированном контейнере — через HTTP CONNECT proxy, helper `tools/ssh_run.py`).
2. Перед изменениями создаём каталог бэкапов только для root:
   ```bash
   install -d -m 700 -o root -g root /root/hardening-backup-20261217
   BK=/root/hardening-backup-20261217
   ```
3. Порядок действий выбран так, чтобы не потерять доступ:
   - сначала добавить SSH-ключ и проверить вход по нему при ещё включённой парольной аутентификации;
   - затем переключить `sshd` на key-only с автоматическим откатом при неудачной проверке;
   - только после этого менять root-пароль, консольный доступ, qemu-ga и GRUB.
4. Все проверки конфигурации (`sshd -t`, `grub-script-check`, `systemctl is-active` и т.п.) выполняются до перезагрузки/перезапуска соответствующих сервисов.

## 1. QEMU Guest Agent: отключение канала выполнения команд

Исходно агент работал от root со всеми RPC (`block-rpcs=`/`allow-rpcs=` пустые), что давало гипервизору `guest-exec`, `guest-file-*`, `guest-set-user-password`, `guest-ssh-*` и т.д.

### 1.1. Allowlist безопасных RPC (защита от ручного запуска агента)
```bash
cat > /etc/qemu/qemu-ga.conf <<'EOF'
[general]
allow-rpcs=guest-sync,guest-sync-delimited,guest-ping,guest-info
EOF
chmod 644 /etc/qemu/qemu-ga.conf
chown root:root /etc/qemu/qemu-ga.conf

# Проверка, что конфиг подхватывается:
/usr/sbin/qemu-ga -D
# Ожидаемо в выводе:
# allow-rpcs=guest-info,guest-ping,guest-sync-delimited,guest-sync
```

### 1.2. Остановка и маскирование сервиса
```bash
systemctl stop qemu-guest-agent
systemctl mask qemu-guest-agent
# Ожидаемо: /etc/systemd/system/qemu-guest-agent.service -> /dev/null
```

### 1.3. Проверка
```bash
systemctl is-active qemu-guest-agent || true   # inactive
systemctl is-enabled qemu-guest-agent || true  # masked
pgrep -a qemu-ga || echo "no qemu-ga process"
journalctl --no-pager -u qemu-guest-agent -n 5
```
В нашем прогоне последний `guest-ping` был в 10:27:47 UTC, сервис остановлен в 10:34:37 UTC, после остановки новых ping/процессов нет.

Примечание: модуль `virtio_console` в ядре встроенный (`builtin`), поэтому `/dev/virtio-ports/*` остаются. Без запущенного гостевого агента эти порты не дают выполнения команд; allowlist в `/etc/qemu/qemu-ga.conf` остаётся дополнительной страховкой.

## 2. SSH: root только по ключу + смена root-пароля

### 2.1. Генерация ключа локально (не на сервере)
```bash
umask 077
ssh-keygen -t ed25519 -N '' -f "$SSH_KEY" -C "root@forgit-hardened-20261217"
cat "${SSH_KEY}.pub"
```

### 2.2. Установка публичного ключа на сервер (по текущему парольному доступу)
```bash
install -d -m 700 -o root -g root /root/.ssh
touch /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys
chown root:root /root/.ssh/authorized_keys
PUBKEY='ssh-ed25519 AAAA... root@forgit-hardened-20261217'  # содержимое .pub
grep -qxF "$PUBKEY" /root/.ssh/authorized_keys || printf '%s\n' "$PUBKEY" >> /root/.ssh/authorized_keys
```

### 2.3. Проверка входа по ключу до отключения пароля
```bash
ssh -i "$SSH_KEY" -o IdentitiesOnly=yes -o PreferredAuthentications=publickey \
    -o ConnectTimeout=10 root@"$VDS_HOST" 'id -u'   # ожидаемо: 0
```
В изолированном контейнере это делается через `SSH_KEY=... python3 tools/ssh_run.py 'id -u'`.

### 2.4. Бэкап и перевод sshd в key-only
```bash
cp -a /etc/ssh/sshd_config.d/00password.conf "$BK/00password.conf.orig"

cat > /etc/ssh/sshd_config.d/00password.conf <<'EOF'
# Hardened 2026-12-17: provider root access revoked
PermitRootLogin prohibit-password
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AuthenticationMethods publickey
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
EOF
chmod 644 /etc/ssh/sshd_config.d/00password.conf
chown root:root /etc/ssh/sshd_config.d/00password.conf

sshd -t
systemctl reload ssh
```
Важно: в `sshd_config.d` действует правило «первое полученное значение выигрывает», поэтому провайдерский `00password.conf` заменён после сохранения бэкапа.

Проверка эффективной конфигурации:
```bash
sshd -T | grep -E '^(permitrootlogin|passwordauthentication|pubkeyauthentication|kbdinteractiveauthentication|authenticationmethods|x11forwarding|allowagentforwarding|allowtcpforwarding) '
```
Ожидаемо: `permitrootlogin without-password` (алиас `prohibit-password`), `passwordauthentication no`, `authenticationmethods publickey`, forwarding'и `no`.

Проверяем новый key-вход отдельным подключением. Если он не работает — **не закрывая текущую сессию** откатываемся:
```bash
cp -a "$BK/00password.conf.orig" /etc/ssh/sshd_config.d/00password.conf
sshd -t && systemctl reload ssh
```

### 2.5. Смена root-пароля (отзыв известного провайдеру пароля)
```bash
# Пароль генерируем вне сервера/репозитория, например:
# NEW_ROOT_PASS="$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')"
printf 'root:%s\n' "$NEW_ROOT_PASS" | chpasswd

# Проверка без вывода хэша целиком:
getent shadow root | cut -d: -f1,2 | cut -c1-16   # ожидаемо: root:$y$...
```
После смены проверяем, что старый пароль отклоняется (`AuthenticationException`/`Permission denied`), а вход по новому ключу работает. Новый root-пароль хранится вне репозитория.

## 3. Консоль: закрытие сессии провайдера и запрет root-логина на tty

### 3.1. Завершение активной root-сессии на tty1
```bash
loginctl list-sessions --no-legend
sid=$(loginctl list-sessions --no-legend | awk '{for(i=1;i<=NF;i++) if($i=="tty1"){print $1; exit}}')
[ -n "$sid" ] && loginctl terminate-session "$sid"
```
В нашем прогоне это была сессия с `login -- root`, `-bash`, `nano sshd_config` (PID 624/699/716). После завершения systemd перезапускает только `agetty` на tty1; залогиненной root-сессии нет.

### 3.2. Запрет root-логина через PAM для `login`
```bash
cp -a /etc/pam.d/login "$BK/pam-login.orig"
```
Перед строкой `@include common-auth` в `/etc/pam.d/login` добавляем:
```
# Hardened 2026-12-17: deny root on local console; root SSH is key-only
auth       requisite  pam_succeed_if.so user != root
```
Проверка синтаксиса и результата:
```bash
grep -n 'pam_succeed_if' /etc/pam.d/login
# Тест в отдельном pty (пароль вводится вручную/через pty, не в history):
timeout 5 script -q -e -c 'login' /dev/null
# Ввести root и пароль; ожидаемо: Login incorrect
journalctl --no-pager -n 20 | grep -E 'pam_succeed_if|FAILED LOGIN'
# Ожидаемо: requirement "user != root" not met by user "root"
```
`/etc/pam.d/login` используется локальными getty/консолью; SSH использует `/etc/pam.d/sshd`, поэтому key-only вход по SSH не затрагивается.

### 3.3. Проверка
```bash
loginctl list-sessions --no-legend
w
ps -eo pid,user,tty,stat,cmd | grep -E 'tty1|agetty|login'
```
Ожидаемо: на tty1 только `agetty`, нет `login`/`bash` под root.

## 4. GRUB: пароль на редактирование/консоль, без recovery/single

Цель: запретить провайдеру редактировать параметры ядра (`init=/bin/bash`, `single`) и открывать GRUB-консоль, но сохранить автоматическую штатную перезагрузку без ввода пароля.

### 4.1. Бэкапы
```bash
for f in /boot/grub/grub.cfg /etc/grub.d/10_linux /etc/default/grub /etc/grub.d/40_custom; do
  b="$BK/$(basename "$f").orig"
  [ -f "$b" ] || cp -a "$f" "$b"
done
```

### 4.2. Пароль GRUB в виде PBKDF2-хэша
```bash
# GRUB_PASS генерируется вне репозитория
HASH=$(printf '%s\n%s\n' "$GRUB_PASS" "$GRUB_PASS" | grub-mkpasswd-pbkdf2 2>&1 | grep -o 'grub\.pbkdf2[^[:space:]]*' | head -n1)
[ -n "$HASH" ] || { echo 'failed to generate hash'; exit 1; }
```

### 4.3. Отключаем recovery-пункт с `single`
Добавить/обеспечить в `/etc/default/grub`:
```
GRUB_DISABLE_RECOVERY="true"
```
Это нужно, потому что recovery-пункт передаёт ядру `single`; если бы он остался и получил `--unrestricted`, провайдер смог бы загрузить single-user без пароля.

### 4.4. `--unrestricted` для штатных пунктов
В `/etc/grub.d/10_linux` заменить строку
```
CLASS="--class gnu-linux --class gnu --class os"
```
на
```
CLASS="--class gnu-linux --class gnu --class os --unrestricted"
```
`--unrestricted` разрешает штатную загрузку без пароля (в т.ч. после авторебута), но редактирование (`e`) и GRUB-консоль (`c`) остаются защищены superuser-паролем.

### 4.5. Superuser и хэш в `/etc/grub.d/40_custom`
В конец файла добавить (файл использует `exec tail -n +3 $0`, поэтому строки после заголовка попадают в `grub.cfg`):
```
# BEGIN HARDENING_GRUB_AUTH
set superusers="grubadmin"
export superusers
password_pbkdf2 grubadmin <HASH>
# END HARDENING_GRUB_AUTH
```
`export superusers` нужен, чтобы ограничение действовало и внутри подменю `Advanced options`.

### 4.6. Генерация и проверка
```bash
update-grub
grep -nE 'set superusers|export superusers|password_pbkdf2|^[[:space:]]*menuentry' /boot/grub/grub.cfg
grep -nE '^[[:space:]]*linux.*(single|recovery|init=)' /boot/grub/grub.cfg || true
grep -q 'recovery mode' /boot/grub/grub.cfg && echo 'BAD: recovery present' || echo 'no recovery entry'
command -v grub-script-check >/dev/null && grub-script-check /boot/grub/grub.cfg && echo 'grub-script-check OK'
```
Ожидаемо в нашем прогоне:
- штатные `menuentry` (Debian и Advanced) имеют `--unrestricted`;
- `single`/`recovery` в `linux`-строках отсутствуют, recovery-пункта нет;
- присутствуют `set superusers="grubadmin"`, `export superusers`, `password_pbkdf2 grubadmin ...`;
- `grub-script-check` — OK;
- пункт `UEFI Firmware Settings` остаётся без `--unrestricted` (защищён паролем; на BIOS-VM безвреден).

При ошибке `update-grub` восстанавливаем файлы из `$BK` и повторяем `update-grub`.

## 5. Итоговая проверка (чек-лист)

```bash
# SSH
sshd -T | grep -E '^(permitrootlogin|passwordauthentication|pubkeyauthentication|authenticationmethods) '
stat -c '%a %U:%G %n' /root /root/.ssh /root/.ssh/authorized_keys
# QEMU Guest Agent
systemctl is-active qemu-guest-agent; systemctl is-enabled qemu-guest-agent; pgrep -a qemu-ga
# Консоль/PAM
grep -n 'pam_succeed_if' /etc/pam.d/login
w; loginctl list-sessions --no-legend
# GRUB
grep -nE 'set superusers|password_pbkdf2|menuentry' /boot/grub/grub.cfg
grub-script-check /boot/grub/grub.cfg
```
В нашем прогоне:
- вход root по SSH — только новым ключом (`Accepted publickey`, `uid=0`);
- старый пароль — отклонён (`AuthenticationException`);
- `qemu-guest-agent` — `inactive`/`masked`, процесса нет, новых ping нет;
- tty1 — только `agetty`, root-сессий нет, PAM-вход root с консоли отклоняется;
- GRUB — recovery/single отсутствуют, пароль на редактирование/консоль задан, `grub.cfg` валиден.

## 6. Бэкапы оригиналов на сервере

`/root/hardening-backup-20261217/` (права 700, root:root):
- `00password.conf.orig`
- `pam-login.orig`
- `10_linux.orig`
- `grub.orig`
- `40_custom.orig`
- `grub.cfg.orig`

## 7. Пределы защиты и остаточные риски

Провайдер владеет гипервизором, RAM и диском VM. Изнутри гостя **нельзя полностью**
закрыть доступ владельца гипервизора:
- он может читать/менять диск VM офлайн (диск не зашифрован) или подключить ISO/rescue;
- может видеть/управлять VNC-консолью и эмулировать клавиатуру;
- может менять конфигурацию VM (виртуальные устройства, порядок загрузки и т.п.).
Текущие меры закрывают штатные каналы: qemu-guest-agent, SSH по паролю, известный провайдеру root-пароль, root-логин на консоли, редактирование GRUB/recovery. Для полной изоляции нужны доверенный провайдер/выделенный сервер, шифрование диска (LUKS) с ключом не на VM, внешний контроль целостности/бэкапы и отзыв доступа в панели провайдера.

## 8. Откат (если понадобится)

На сервере из root-сессии:
```bash
BK=/root/hardening-backup-20261217
cp -a "$BK/00password.conf.orig" /etc/ssh/sshd_config.d/00password.conf && sshd -t && systemctl reload ssh
cp -a "$BK/pam-login.orig" /etc/pam.d/login
systemctl unmask qemu-guest-agent && systemctl start qemu-guest-agent
rm -f /etc/qemu/qemu-ga.conf
cp -a "$BK/10_linux.orig" /etc/grub.d/10_linux
cp -a "$BK/grub.orig" /etc/default/grub
cp -a "$BK/40_custom.orig" /etc/grub.d/40_custom
cp -a "$BK/grub.cfg.orig" /boot/grub/grub.cfg
update-grub
```
Примечание: откат вернёт парольную аутентификацию и старый root-пароль из `/etc/shadow` не восстановит — пароль при необходимости задаётся заново через `chpasswd`.
