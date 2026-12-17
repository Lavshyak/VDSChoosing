# План и чек-лист аудита VDS ([ДАННЫЕ УДАЛЕНЫ] / [ДАННЫЕ УДАЛЕНЫ])

Дата: 2026-12-17. Режим: read-only аудит (на сервере ничего не меняли; для проверки обновлений использовали временные `/tmp/aptlists` и `/tmp/aptcache`, затем удалили).

## Как проверяли
- [x] Подключение через HTTP CONNECT proxy `[ДАННЫЕ УДАЛЕНЫ]:3128` (прямой TCP из контейнера недоступен).
- [x] Сбор базовой информации: hostname, uname, `/etc/os-release`, uptime, users/groups/shadow, sudoers.
- [x] SSH: `sshd_config`, `sshd_config.d`, `sshd -T`, host keys, authorized_keys, `.ssh`, `.rhosts`.
- [x] Процессы (`ps auxwwf`), listening ports (`ss -tulpn`), systemd units/timers/services, cron/at.
- [x] Пакеты: `dpkg -l`, `apt-mark showmanual`, `dpkg -V`, `dpkg --audit`, источники apt, история apt, `unattended-upgrades`.
- [x] Файловая система: файлы с ctime/mtime после установки, non-package файлы в `/etc`, `/usr`, `/var`, `/opt`, `/srv`, `/root`, `/home`, `/usr/local`, `/tmp`.
- [x] PAM, NSS, `/etc/profile*`, bashrc, environment, ld.so.preload, ld.so.conf.
- [x] Kernel modules, `/etc/modules*`, `/etc/initramfs-tools`, initrd содержимое, GRUB, `/boot`.
- [x] SUID/SGID, capabilities, AppArmor/SELinux, sysctl, mount/fstab/lsblk, CPU/RAM hotplug.
- [x] Логи: journalctl (текущий и прошлый boot), wtmp/last/who, попытки брутфорса SSH.
- [x] Сеть: interfaces, routes, DNS, firewall (`nft`, `iptables`, `ufw`, `fail2ban`).
- [x] Виртуализация/управление: qemu-guest-agent, virtio-ports, SPICE, консольная сессия tty1.
- [x] Проверка доступных обновлений через изолированный `apt-get update` в `/tmp` + `-s upgrade/dist-upgrade`.
- [x] Проверка plaintext-пароля/подозрительных строк в конфигах (grep по `/etc`, `/root`, `/usr/local`, `/opt`, `/home`, `/var/spool`).
- [ ] (не требуется/не делали) Активное сканирование сети/эксплуатация уязвимостей, изменение конфигурации сервера, аудит гипервизора провайдера.

## Что обнаружено
- [Критично] qemu-guest-agent запущен root, все RPC разрешены (`guest-exec`, `guest-file-*`, `guest-set-user-password`, `guest-ssh-add-authorized-keys`). Провайдер/гипервизор имеет root-доступ.
- [Высокий] Включён SSH root-логин по паролю (`00password.conf`), порт 22 открыт в IPv4/IPv6, нет firewall/fail2ban, идут активные попытки брутфорса (206 failed за ~час).
- [Высокий] 112 пакетов требуют обновления (security: libc6, openssl, systemd, dbus, openssh, kernel 6.12.122 и др.); автоматические обновления не работают (`unattended-upgrades` отсутствует), списки apt устарели (май 2026), хотя сеть до зеркала есть.
- [Средний] Оставлена активная root-сессия на tty1 (`login -- root` с 09:30, `nano sshd_config` с 09:31), swap-файл `/etc/ssh/.sshd_config.swp`, `/root/.lesshst`; признак доступа провайдера через консоль.
- [Средний] Статическая сеть с жёстко прописанным IP/MAC/gateway; кастомное udev-правило online CPU/RAM; initramfs `bochs`; нет swap; диск без шифрования; GRUB без пароля.
- [Средний] Root-пароль в `/etc/shadow` — legacy `$6$` SHA-512crypt; `pam_faillock` не включён; `PASS_MAX_DAYS 99999`; `kptr_restrict=0`, `ptrace_scope=0`; AppArmor формально включён, но enforce только 6 профилей, sshd не профилируется; нет sudo (только root).
- [Информационно] Явных юзерспейс-бэкдоров/руткитов не найдено: `dpkg -V` чист, нет лишних пользователей/UID0/authorized_keys/LD_PRELOAD/setuid-аномалий/кастомных cron/systemd/бинарников; `/root/.ssh` пуст; host keys сгенерированы при первом boot 2026-12-17 09:08 (уникальные, права корректные).
- [Информационно] Установлен минимальный Debian 13.4 trixie, 1 vCPU, 1.9 GiB RAM, 30 GiB диск, пакетов 309.

## Рекомендации (после согласования с пользователем)
1. Добавить SSH-ключ, отключить `PasswordAuthentication` и `PermitRootLogin` (или `prohibit-password`), удалить/переименовать `00password.conf`, создать непривилегированного пользователя (поставить `sudo`), сменить root-пароль.
2. Установить/настроить firewall (nftables/ufw или firewall провайдера), fail2ban, ограничить SSH по IP/VPN, отключить ненужные `X11Forwarding`, `AllowAgentForwarding`, `AllowTcpForwarding`.
3. Выполнить `apt-get update && apt-get full-upgrade`, установить `unattended-upgrades`, перезагрузиться на новое ядро 6.12.122, проверить `needrestart`/перезапуск сервисов.
4. Разобраться с tty1-сессией и `.sshd_config.swp`; завершить/удалить после подтверждения, что это не нужная сессия; проверить у провайдера, зачем был консольный вход.
5. Оценить доверие к провайдеру: qemu-guest-agent можно остановить/заблокировать RPC, но гипервизор всё равно имеет доступ к RAM/диску и консоли; для бизнеса — доверенный провайдер/выделенное железо, шифрование диска, внешний мониторинг целостности.
6. Зафиксировать статическую сеть/бэкапы/мониторинг; при клонировании VM учитывать MAC/IP.
