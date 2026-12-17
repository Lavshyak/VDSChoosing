# Отчёт по аудиту ОС VDS `[ДАННЫЕ УДАЛЕНЫ]` ([ДАННЫЕ УДАЛЕНЫ])

Дата аудита: 2026-12-17 (UTC). Доступ: root по SSH, порт 22. Аудит read-only, сервер не изменялся.

## Краткий вывод
ОС — минимальный Debian GNU/Linux 13.4 (trixie), ядро `6.12.85+deb13-amd64`, 1 vCPU, ~2 GiB RAM, диск 30 GiB ext4 без шифрования/swap. Явных классических «закладок» в файлах ОС (лишние пользователи, authorized_keys, cron/systemd-юниты, LD_PRELOAD, подменённые пакеты, бинарники в `/usr/local`/`/opt`) **не найдено**. Однако есть несколько серьёзных проблем, из-за которых систему нельзя считать безопасной для бизнеса «как есть»:

1. **Критично: QEMU Guest Agent работает от root со всеми RPC-командами** — провайдер/гипервизор может выполнять команды в гостевой ОС от root, читать/писать файлы, менять пароли и добавлять SSH-ключи.
2. **Высокий риск: включён SSH-вход root по паролю**, порт 22 открыт в интернет (IPv4+IPv6), firewall и fail2ban отсутствуют; в журнале уже идут активные попытки подбора (206 failed password за первый час).
3. **Высокий риск: система не обновлена** — доступно 112 обновлений, включая security-обновления libc6, OpenSSL, systemd, D-Bus, OpenSSH, qemu-guest-agent и ядра (6.12.122); автоматические обновления не установлены/не работают.
4. **Следы доступа провайдера/консоли**: на tty1 висит активная root-сессия (`login -- root` с 09:30, `nano sshd_config` с 09:31), в `/etc/ssh/` лежит `.sshd_config.swp`, в `/root/.lesshst`. Сам `sshd_config` не изменён; кастомный drop-in — `00password.conf`.
5. **Эксплуатационные «приколы» образа**: статическая сеть с жёстким IP/MAC, кастомное udev-правило online CPU/RAM, `bochs` в initramfs, отсутствие sudo, legacy `$6$` хэш root-пароля.

---

## 1. Критично: QEMU Guest Agent = удалённое выполнение команд от root со стороны хоста

- Процесс: `/usr/sbin/qemu-ga` (PID 473, root), слушает virtio-порт `/dev/virtio-ports/org.qemu.guest_agent.0` -> `/dev/vport4p1` (права `crw------- root root`).
- Конфигурация: `/usr/sbin/qemu-ga -D`:
  ```
  [general]
  method=virtio-serial
  path=/dev/virtio-ports/org.qemu.guest_agent.0
  block-rpcs=
  allow-rpcs=
  ```
  То есть **ни один RPC не заблокирован**. `qemu-ga -b help` перечисляет доступные команды, среди них:
  `guest-exec`, `guest-exec-status`, `guest-file-open/read/write/seek/flush/close`, `guest-set-user-password`, `guest-ssh-add-authorized-keys`, `guest-ssh-remove-authorized-keys`, `guest-shutdown`, `guest-set-time`, `guest-fstrim` и др.
- Последствия: тот, кто управляет гипервизором/QMP (провайдер VDS), может без пароля выполнить любую команду от root в гостевой ОС, читать/записывать любые файлы, добавить свой SSH-ключ, сменить пароль root. Это не «вирус в образе», но фактически встроенный канал полного контроля со стороны провайдера.
- Дополнительно присутствует virtio-порт `com.redhat.spice.0` -> `/dev/vport4p2` (SPICE-канал для консоли/буфера обмена; процесс агента в guest не запущен).
- Даже при остановке/блокировке qemu-ga гипервизор сохраняет доступ к RAM/диску и консоли VM, поэтому провайдер должен быть доверенным.

**Рекомендация:** если управление агентом не нужно — остановить/отключить `qemu-guest-agent`, по возможности пересобрать/установить ОС из доверенного образа; для бизнеса использовать доверенного провайдера/выделенный сервер, шифрование диска и внешний контроль целостности. Полностью закрыть доступ гипервизора изнутри VM нельзя.

---

## 2. Высокий риск: SSH root-логин по паролю + открытый порт 22 + брутфорс

- Кастомный drop-in провайдера: `/etc/ssh/sshd_config.d/00password.conf` (создан 2025-11-27 13:36 при сборке образа):
  ```
  PermitRootLogin yes
  PasswordAuthentication yes
  ```
- `sshd -T` (фактическая конфигурация):
  - `permitrootlogin yes`
  - `passwordauthentication yes`
  - `pubkeyauthentication yes`
  - `kbdinteractiveauthentication no`
  - `permitemptypasswords no`
  - `x11forwarding yes`
  - `allowtcpforwarding yes`
  - `allowagentforwarding yes`
  - `maxauthtries 6`
  - `logingracetime 120`
  - `listenaddress 0.0.0.0:22`, `[::]:22`
- Порт 22 — единственный слушающий TCP-порт (`ss -tulpn`), доступен из интернета по IPv4 и IPv6.
- Firewall отсутствует: `nft list ruleset` пуст, `nftables` disabled/inactive, `iptables` не установлен, `ufw` и `fail2ban` отсутствуют. PAM `pam_faillock` не включён.
- В журнале текущей загрузки уже **206 неудачных попыток входа по паролю** (в основном перебор `root`/`ubuntu`):
  - 195 — `[ДАННЫЕ УДАЛЕНЫ]`
  - 8 — `[ДАННЫЕ УДАЛЕНЫ]`
  - 2 — `[ДАННЫЕ УДАЛЕНЫ]`
  - 1 — `[ДАННЫЕ УДАЛЕНЫ]`
- `/root/.ssh` пуст, `authorized_keys` отсутствуют — ключей для входа нет, вход только по паролю.
- Хэш root в `/etc/shadow` — `$6$...` (SHA-512crypt, 5000 итераций), несмотря на `ENCRYPT_METHOD YESCRYPT` в `login.defs` (для новых паролей). Срок действия пароля `99999` дней. Пароль root знает провайдер (он его устанавливал).
- Host keys (`rsa`, `ecdsa`, `ed25519`) сгенерированы при первом запуске 2026-12-17 09:08, права 600/644 — это хорошо (не зашиты в образ).

**Рекомендация:** добавить SSH-ключ, отключить `PasswordAuthentication` и `PermitRootLogin` (или `prohibit-password`), удалить/исправить `00password.conf`, создать непривилегированного пользователя и поставить `sudo`, сменить root-пароль, ограничить SSH по IP/VPN, включить firewall/fail2ban, отключить ненужные `X11Forwarding`/`AllowAgentForwarding`/`AllowTcpForwarding`.

---

## 3. Высокий риск: устаревшая ОС, security-обновления не установлены, автообновления не работают

- Установленные списки apt (`/var/lib/apt/lists`) датированы мартом–маем 2026; `apt-get -s upgrade` на них показывает 0 обновлений (ложное ощущение актуальности).
- `unattended-upgrades` **не установлен**; файла `20auto-upgrades` нет. `apt-daily-upgrade.service` отработал 09:48, но фактически ничего не обновил, т.к. `unattended-upgrade` отсутствует.
- Исходящая сеть до `deb.debian.org` с сервера работает (HTTP 200, `Last-Modified: Sat, 21 Nov 2026`).
- Изолированная проверка (`apt-get update` в `/tmp`, без изменения системы) против текущих `trixie`/`trixie-security` на 2026-12-17 показала:
  - **112 пакетов к обновлению**, 1 kept back (`linux-image-amd64`; `dist-upgrade` тянет `6.12.122-1`).
  - Среди обновлений: `libc6` 2.41-12+deb13u6, `openssl`/`libssl3t64` 3.5.10-1~deb13u1, `systemd` 257.13-1~deb13u1, `dbus` 1.16.6, `openssh-server`, `qemu-guest-agent`, `libpam-systemd`, `libgnutls30t64`, `libxml2`, `perl`, `python3.13`, `grub`, `linux-image-amd64` 6.12.122-1 и др.
- Текущее ядро `6.12.85-1` от 2026-04-30; система собрана/обновлена в мае 2026 и с тех пор не обновлялась.

**Рекомендация:** `apt-get update && apt-get full-upgrade`, установить `unattended-upgrades`, настроить автообновления безопасности, перезагрузиться на новое ядро, проверить необходимость рестарта сервисов (`needrestart` или вручную).

---

## 4. Средний риск / «приколы» образа провайдера

### 4.1. Активная root-сессия на консоли tty1 и следы nano
- `ps`: `login -- root` (PID 624, tty1), `-bash` (PID 699, с 09:30:32), `nano sshd_config` (PID 716, с 09:31:30).
- `last`: `root tty1 ... still logged in` с 09:30:32; в journal `login[624]: ROOT LOGIN ON tty1`.
- В `/etc/ssh/` лежит `/etc/ssh/.sshd_config.swp` (1024 байта, только заголовок nano, без текста конфига), в `/root/.lesshst` — 20 байт (заголовок), `/root/.local/share/nano` создан в 09:31.
- `/etc/ssh/sshd_config` при этом не изменён (mtime 2025-08-01, birth 2025-11-27 — как у пакета), т.е. nano открывали, но не сохраняли.
- Это означает, что кто-то (вероятно, провайдер/установщик через VNC/консоль) входил под root в 09:30 и оставил открытую сессию и редактор. Для продакшена это подозрительно и требует выяснения/закрытия.

### 4.2. Сеть и виртуализация
- `/etc/network/interfaces`: статический IP `[ДАННЫЕ УДАЛЕНЫ]/32`, gateway `[ДАННЫЕ УДАЛЕНЫ]` `onlink`, MAC `[ДАННЫЕ УДАЛЕНЫ]`, DNS `[ДАННЫЕ УДАЛЕНЫ] [ДАННЫЕ УДАЛЕНЫ]`. При смене IP/MAC/клонировании VM сеть может отвалиться или возникнуть конфликт.
- `/etc/udev/rules.d/10-cpu-ram.rules` — кастомное правило провайдера: при `add` переводит offline CPU/RAM в online:
  ```
  SUBSYSTEM=="cpu", ACTION=="add", TEST=="online", ATTR{online}=="0", ATTR{online}="1"
  SUBSYSTEM=="memory", ACTION=="add", TEST=="state", ATTR{state}=="offline", ATTR{state}="online"
  ```
  Сейчас 1 CPU (possible=0) и все блоки памяти online. Не бэкдор, но признак провайдерской обвязки/hotplug.
- `/etc/initramfs-tools/modules` содержит добавленный `bochs` (видеодрайвер QEMU); initramfs стандартный, кроме этого.
- `/dev/virtio-ports/com.redhat.spice.0` присутствует (SPICE-консоль провайдера).
- Обнаружение: DMI Red Hat KVM, QEMU USB Tablet/CCID, virtio-blk/net/rng/balloon, CD-ROM QEMU.

### 4.3. Ресурсы/диск/загрузка
- 1 vCPU (Intel Xeon Gold 6148), 1.9 GiB RAM, swap 0, `/dev/vda2` 30 GiB ext4 (занято ~1 GiB), UEFI нет (BIOS/GRUB PC), шифрования диска нет, GRUB без пароля.
- `/tmp` — tmpfs с `nosuid,nodev`, но без `noexec`; `/dev/shm` — tmpfs без `noexec` (мелкие hardening-замечания).
- `kernel.dmesg_restrict=1`, `fs.protected_hardlinks/symlinks=1`, `unprivileged_bpf_disabled=2`, но `kernel.kptr_restrict=0`, `kernel.yama.ptrace_scope=0` (для многопользовательской системы слабее).
- AppArmor включён, но в enforce только 6 профилей (`man`, `lsb_release`, `nvidia_modprobe` и т.п.); профиля для sshd нет — как серверная hardening-мера почти не помогает.

### 4.4. Учётные записи/аутентификация/пакеты
- Единственный пользователь с реальным shell и паролем — `root` (плюс системные `nologin`/`false`/`sync`). Дополнительных UID 0 нет.
- `sudo` не установлен — все администраторы работают только как root (нет разделения привилегий/аудита).
- PAM — стандартный Debian: `pam_unix.so nullok` в `common-auth`, `pam_faillock` не подключён, ограничений на неудачные попытки нет.
- Установлено 309 пакетов; есть `python3`, `perl`, `wget`, `netcat-traditional`, `inetutils-telnet` (клиент), `busybox` — удобно для постэксплуатации, но не уязвимость само по себе. Компилятора нет.
- `/etc/apt/sources.list` — только официальный Debian trixie (main/contrib/non-free/non-free-firmware) + `trixie-updates` + `trixie-security`; включены `deb-src` (можно отключить, если не нужны исходники). Сторонних репозиториев нет.
- Root `.bashrc`/`.profile`, `/etc/profile`, `/etc/bash.bashrc`, `/etc/environment`, PAM, NSS — стандартные, без подозрительных команд.

---

## 5. Что проверено и не показало следов бэкдоров
- `dpkg -V` — расхождений по файлам пакетов нет (только отсутствуют каталоги `/var/cache/apt/archives`).
- Нет файлов с подозрительными именами/ключами: `authorized_keys`, `id_rsa`, `*.pem` (кроме публичных host key в `/etc/ssh`), `/root/.ssh` пуст, `/root/.rhosts`/`.shosts` отсутствуют.
- Нет `LD_PRELOAD`, `/etc/ld.so.preload` отсутствует; `ld.so.conf.d` стандартный.
- SUID/SGID — только стандартные Debian (`su`, `passwd`, `mount`, `umount`, `chsh`, `chfn`, `gpasswd`, `newgrp`, `crontab`, `chage`, `expiry`, `unix_chkpwd`, `dotlockfile`, `ssh-keysign`, `dbus-daemon-launch-helper`). Capabilities (`getcap -r /`) пусто.
- Нет кастомных cron-заданий, `/etc/cron.d` только `e2scrub_all`, crontab root пуст, systemd timers стандартные, кастомных unit-файлов в `/etc/systemd/system` нет, masked только стандартные (`cryptdisks*`, `hwclock`, `x11-common`).
- В `/usr/local/bin`, `/usr/local/sbin`, `/opt`, `/srv`, `/home` пусто; в `/usr/local/share` только CA-сертификаты.
- Нет подозрительных строк (`curl`, `wget`, `base64 -d`, `bash -i`, `/dev/tcp`, `nc -e`, `socat`, `LD_PRELOAD`, `authorized_keys` и т.п.) в `/etc`, `/root`, `/usr/local/bin`, `/usr/local/sbin`, `/opt`, `/home`, `/var/spool`, `/var/tmp` (кроме стандартных комментариев/конфигов).
- Модули ядра — стандартные Debian (нет сторонних `.ko`), `/etc/modules` пуст, `/etc/modprobe.d` только `amd64-microcode-blacklist.conf`.
- Initrd — стандартный, без кастомных hooks/scripts (только добавлен `bochs`).
- Логи: `journalctl` показывает два boot (09:09:24 и 09:10:26 2026-12-17), первый — короткий, второй — текущий; подозрительных сервисов нет. `/var/log/installer` пуст.
- В `/etc/passwd`/`group`/`gshadow` нет скрытых пользователей/групп; `/etc/shadow` только root с реальным хэшем.

---

## 6. Приоритетный план действий (для владельца)
1. **Сейчас:** сменить root-пароль, добавить SSH-ключ, отключить `PasswordAuthentication`/`PermitRootLogin` (удалить `00password.conf`), поставить firewall/fail2ban (или включить внешний firewall провайдера), закрыть/проверить tty1-сессию и удалить `.sshd_config.swp`.
2. **В ближайшее время:** создать отдельного sudo-пользователя (установить `sudo`), отключить `X11Forwarding`/`AllowAgentForwarding`/`AllowTcpForwarding`, настроить `unattended-upgrades`, выполнить полное обновление и перезагрузку на новое ядро.
3. **Архитектурно:** решить вопрос доверия к провайдеру с учётом qemu-guest-agent (все RPC открыты), SPICE-порта, консольной сессии и доступа гипервизора к RAM/диску; для критичного бизнеса — доверенный провайдер/выделенный сервер, шифрование диска, бэкапы, мониторинг целостности и внешний firewall.
4. **Проверить у провайдера:** зачем был вход на tty1 в 09:30 и открыт `nano sshd_config`; есть ли внешний firewall/панель управления с доступом к VM; можно ли отключить qemu-guest-agent/SPICE.

## Приложения
- `PLAN.md` — чек-лист проверок.
- `AGENTS_MEMORY.md` — заметки для следующих сессий (подключение через прокси, helper, ключевые факты).
- `HARDENING.md` — выполненное ограничение root-доступа провайдера и воспроизводимый ранбук (без IP и секретов).
- `evidence/` — сырые выдержки из проверок.
