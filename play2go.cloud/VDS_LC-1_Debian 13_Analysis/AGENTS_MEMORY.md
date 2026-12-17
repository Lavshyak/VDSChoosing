# AGENTS_MEMORY — аудит VDS `[ДАННЫЕ УДАЛЕНЫ]`

## Подключение к серверу
- Хост: `[ДАННЫЕ УДАЛЕНЫ]`, порт `22`, пользователь `root`.
- Пароль root: был передан пользователем в чате; **в репозиторий не сохраняю**. Старый пароль отозван 2026-12-17, SSH переведён на key-only.
- Новый приватный SSH-ключ: `/tmp/opencode/root_ed25519` (вне репозитория). Запуск: `SSH_KEY=/tmp/opencode/root_ed25519 python3 tools/ssh_run.py 'команда'` (helper `tools/ssh_run.py` поддерживает `SSH_KEY`).
- Новый root-пароль и GRUB-пароль лежат в `/tmp/opencode/root_password.txt` и `/tmp/opencode/grub_password.txt` (в репозиторий не коммитить).
- В этом окружении прямой исходящий TCP к `[ДАННЫЕ УДАЛЕНЫ]:22` недоступен (`Network is unreachable`): контейнер без default route.
- Работает HTTP-прокси `[ДАННЫЕ УДАЛЕНЫ]:3128` ([ДАННЫЕ УДАЛЕНЫ]). SSH идёт через `CONNECT [ДАННЫЕ УДАЛЕНЫ]:22 HTTP/1.1`.
- Paramiko установлен в `/config/.local/lib/python3.14/site-packages` (через `python3 -m pip install paramiko`).
- Рабочий helper: `/tmp/opencode/ssh_run.py` (старый, с паролем) и `/tmp/opencode/ssh_key_run.py` (по ключу); для репозитория — `tools/ssh_run.py` с `SSH_KEY=...`.
- 2026-12-17 выполнено ограничение root-доступа провайдера; подробный воспроизводимый ранбук — `HARDENING.md`. Итог: `qemu-guest-agent` остановлен/замаскирован + allowlist RPC; SSH только по ключу (`PermitRootLogin prohibit-password`, `PasswordAuthentication no`); root-пароль сменён; tty1-сессия провайдера убита; root-логин на консоли запрещён через PAM (`pam_succeed_if.so user != root`); GRUB защищён паролем, recovery отключён, штатные пункты `--unrestricted`. Бэкапы оригиналов на сервере: `/root/hardening-backup-20261217/`.

## Что уже проверено (кратко)
Смотри `PLAN.md` (чек-лист), `REPORT.md` (выводы) и `METHODOLOGY.md` (пошаговые команды для воспроизведения проверок). Сырые выдержки — в `evidence/`.

Главные находки:
1. **QEMU Guest Agent запущен от root со ВСЕМИ RPC включёнными** (`block-rpcs=`, `allow-rpcs=` пустые): `guest-exec`, `guest-file-*`, `guest-set-user-password`, `guest-ssh-add-authorized-keys` и т.д. Это фактически root-доступ со стороны гипервизора/провайдера.
2. **SSH root-логин по паролю включён** провайдерским drop-in `/etc/ssh/sshd_config.d/00password.conf` (`PermitRootLogin yes`, `PasswordAuthentication yes`), порт 22 слушает `0.0.0.0` и `[::]`; нет firewall/fail2ban; в журнале уже 206 failed password за текущую загрузку.
3. **Система не обновлена**: 112 пакетов доступны к обновлению (включая security: libc6, openssl, systemd, dbus, openssh, kernel 6.12.122), `unattended-upgrades` не установлен, списки apt от мая 2026. Исходящая сеть до deb.debian.org с сервера работает.
4. **Оставлена активная root-консоль**: tty1, `login -- root` с 09:30, `bash`, `nano sshd_config` с 09:31; в `/etc/ssh/` лежит `.sshd_config.swp`, в `/root/.lesshst`. Сам `sshd_config` не изменён (mtime 2025-08-01), кастомный только `00password.conf`.
5. Явных вредоносных файлов/юзерспейс-бэкдоров не найдено: `dpkg -V` чист (кроме отсутствующих `/var/cache/apt/archives`), нет лишних пользователей/UID 0/authorized_keys/LD_PRELOAD/setuid-аномалий/кастомных cron/systemd/юнитов/бинарников в `/usr/local`, `/opt`, `/srv`, `/home`; `/root/.ssh` пуст; пакеты и конфиги в основном стандартные Debian 13.4.

## Важные пути/факты
- `/etc/ssh/sshd_config.d/00password.conf` — создан 2025-11-27 13:36 при сборке образа провайдером.
- `/etc/udev/rules.d/10-cpu-ram.rules` — кастомное правило провайдера: online CPU/RAM hotplug.
- `/etc/initramfs-tools/modules` — добавлен `bochs` (видео QEMU).
- `/etc/network/interfaces` — статический IP `[ДАННЫЕ УДАЛЕНЫ]/32`, gw `[ДАННЫЕ УДАЛЕНЫ]` onlink, MAC `[ДАННЫЕ УДАЛЕНЫ]`, DNS [ДАННЫЕ УДАЛЕНЫ]/[ДАННЫЕ УДАЛЕНЫ].
- `/dev/virtio-ports/org.qemu.guest_agent.0` -> `/dev/vport4p1` (qemu-ga PID 473 root).
- `/dev/virtio-ports/com.redhat.spice.0` -> `/dev/vport4p2` (SPICE-порт присутствует, агент не запущен).
- `qemu-ga -D` показывает `block-rpcs=` и `allow-rpcs=` пустыми.
- `sshd -T`: `permitrootlogin yes`, `passwordauthentication yes`, `pubkeyauthentication yes`, `x11forwarding yes`, `allowtcpforwarding yes`, `allowagentforwarding yes`, `maxauthtries 6`, `permitemptypasswords no`, `kbdinteractiveauthentication no`.
- `nft list ruleset` пуст; `nftables` disabled/inactive; `iptables`/ufw/fail2ban отсутствуют.
- `apt-get -s upgrade` на штатных списках показывает 0, т.к. списки старые; изолированный `apt-get update` в `/tmp` (не меняя систему) показал 112 upgradable / 1 kept back (`linux-image-amd64`; dist-upgrade тянет 6.12.122-1).
- `unattended-upgrades` не установлен; `apt-daily-upgrade.service` 09:48 отработал вхолостую.
- `dpkg -V` не показал изменённых файлов пакетов (только missing `/var/cache/apt/archives`).
- Нет `sudo`; администрирование только root.
- Root hash в `/etc/shadow` — legacy `$6$` SHA-512crypt (5000 rounds), несмотря на `ENCRYPT_METHOD YESCRYPT` для новых паролей; срок действия 99999.
- Журнал: 206 `Failed password` за текущий boot: 195×[ДАННЫЕ УДАЛЕНЫ], 8×[ДАННЫЕ УДАЛЕНЫ], 2×[ДАННЫЕ УДАЛЕНЫ], 1×[ДАННЫЕ УДАЛЕНЫ].

## Что не делать без необходимости
- Не менять систему на сервере без согласования с пользователем (аудит был read-only; изменения по ограничению доступа провайдера выполнены 2026-12-17 и описаны в `HARDENING.md`).
- Не убивать активную tty1-сессию и не удалять `.sshd_config.swp` без согласования — это улики/возможно сессия провайдера. (2026-12-17 tty1-сессия завершена в рамках ограничения доступа; `.sshd_config.swp` не удаляли.)
- Не коммитить пароль root, приватные ключи, GRUB-пароль и IP VDS в git; в репозитории использовать `[ДАННЫЕ УДАЛЕНЫ]`/переменные окружения.

## Полезные команды для повторной проверки
- `sshd -T | grep -E 'permitrootlogin|passwordauthentication|...'`
- `/usr/sbin/qemu-ga -D`
- `journalctl -b --no-pager | grep 'Failed password'`
- `dpkg -V`
- `comm -23 <(find ... | sort) <(cat /var/lib/dpkg/info/*.list | sort -u)` для поиска неппакетных файлов.
