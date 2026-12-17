# Сырые выдержки проверок (2026-12-17)

## SSH effective config (sshd -T)
```
port 22
listenaddress [::]:22
listenaddress 0.0.0.0:22
usepam yes
logingracetime 120
maxauthtries 6
permitrootlogin yes
pubkeyauthentication yes
passwordauthentication yes
kbdinteractiveauthentication no
x11forwarding yes
strictmodes yes
permitemptypasswords no
gatewayports no
allowtcpforwarding yes
allowagentforwarding yes
authorizedkeyscommand none
authorizedkeyscommanduser none
authorizedkeysfile .ssh/authorized_keys .ssh/authorized_keys2
subsystem sftp /usr/lib/openssh/sftp-server
maxstartups 10:30:100
permittunnel no
permituserenvironment no
```
`ssh -V`: `OpenSSH_10.0p2 Debian-7+deb13u2, OpenSSL 3.5.5 27 Jan 2026`
Пакет: `openssh-server 1:10.0p1-7+deb13u2`.

## /etc/ssh/sshd_config.d/00password.conf
```
PermitRootLogin yes
PasswordAuthentication yes
```
stat: size 47, mtime 2025-11-27 13:36:00, birth 2025-11-27 13:36:00.

## Активная консольная сессия
```
PID 624 PPID 1 login -- root (tty1), started 09:10:35
PID 699 PPID 624 -bash, started 09:30:32
PID 716 PPID 699 nano sshd_config, started 09:31:30, cwd /etc/ssh
/root/.lesshst: 20 bytes (2026-12-17 09:30:43)
/etc/ssh/.sshd_config.swp: 1024 bytes (2026-12-17 09:31:30), только заголовок nano
/etc/ssh/sshd_config: mtime 2025-08-01, birth 2025-11-27 (не изменён)
```
journal:
```
Dec 17 09:30:32 [ДАННЫЕ УДАЛЕНЫ] login[624]: pam_unix(login:session): session opened for user root(uid=0) by root(uid=0)
Dec 17 09:30:32 [ДАННЫЕ УДАЛЕНЫ] login[624]: ROOT LOGIN ON tty1
```

## QEMU Guest Agent
```
PID 473 root /usr/sbin/qemu-ga
fd 4 -> /dev/vport4p1
/dev/virtio-ports/org.qemu.guest_agent.0 -> ../vport4p1
/dev/virtio-ports/com.redhat.spice.0 -> ../vport4p2
crw------- 1 root root 245,1 /dev/vport4p1
crw------- 1 root root 245,2 /dev/vport4p2
```
`/usr/sbin/qemu-ga -D`:
```
[general]
daemon=false
method=virtio-serial
path=/dev/virtio-ports/org.qemu.guest_agent.0
pidfile=/var/run/qemu-ga.pid
statedir=/var/run
verbose=false
retry-path=false
block-rpcs=
allow-rpcs=
```
`qemu-ga -b help` (доступные RPC): guest-exec, guest-exec-status, guest-file-open/close/read/write/seek/flush, guest-set-user-password, guest-ssh-get/add/remove-authorized-keys, guest-shutdown, guest-fsfreeze-*, guest-fstrim, guest-set-time, guest-set-vcpus, guest-set-memory-blocks, guest-network-get-interfaces, guest-get-users, guest-get-osinfo и др.

## Firewall / ports
- `ss -tulpn`: только `0.0.0.0:22` и `[::]:22` (sshd PID 626).
- `nft list ruleset` — пусто; `nftables` disabled/inactive; `iptables` не установлен; `ufw`/`fail2ban-client` отсутствуют.

## Брутфорс SSH (текущий boot)
```
206 Failed password
195 [ДАННЫЕ УДАЛЕНЫ]
8   [ДАННЫЕ УДАЛЕНЫ]
2   [ДАННЫЕ УДАЛЕНЫ]
1   [ДАННЫЕ УДАЛЕНЫ]
```
Примеры целей: invalid user `ubuntu`, user `root`.

## Сеть / udev / initramfs
`/etc/network/interfaces`:
```
auto lo
iface lo inet loopback

auto ens3
iface ens3 inet static
    address   [ДАННЫЕ УДАЛЕНЫ]
    netmask   255.255.255.255
    gateway   [ДАННЫЕ УДАЛЕНЫ]
    hwaddress ether [ДАННЫЕ УДАЛЕНЫ]
    dns-nameservers [ДАННЫЕ УДАЛЕНЫ] [ДАННЫЕ УДАЛЕНЫ]
```
`/etc/udev/rules.d/10-cpu-ram.rules`:
```
SUBSYSTEM=="cpu", ACTION=="add", TEST=="online", ATTR{online}=="0", ATTR{online}="1"
SUBSYSTEM=="memory", ACTION=="add", TEST=="state", ATTR{state}=="offline", ATTR{state}="online"
```
`/etc/initramfs-tools/modules`: содержит `bochs`.
`/etc/modules`: пусто (только комментарии).
`/etc/apt/sources.list`: стандартный Debian trixie main/contrib/non-free/non-free-firmware + trixie-updates + trixie-security, deb-src включён.

## Обновления
- Штатные списки apt: файлы от 2026-03-14 / 2026-05-08, `apt-get -s upgrade` = 0.
- `unattended-upgrades`: не установлен; `/etc/apt/apt.conf.d/20auto-upgrades` отсутствует.
- `apt-daily-upgrade.service` 09:48:03–09:48:04 отработал вхолостую.
- Исходящая сеть: `wget --spider https://deb.debian.org/debian/dists/trixie/InRelease` -> HTTP 200, Last-Modified Sat, 21 Nov 2026 09:19:34 GMT.
- Изолированный `apt-get update` в `/tmp` + `-s upgrade`: **112 upgraded, 0 newly installed, 0 to remove, 1 kept back** (`linux-image-amd64`; dist-upgrade тянет `linux-image-amd64 6.12.122-1`).
- Примеры версий: libc6 2.41-12+deb13u6, openssl/libssl3t64 3.5.10-1~deb13u1, systemd 257.13-1~deb13u1, dbus 1.16.6, libgnutls30t64 3.8.9-3+deb13u4, libxml2, libpcre2-8-0, perl, python3.13, grub-pc 2.12-9+deb13u4, openssh-server, qemu-guest-agent и др.

## Система / ресурсы
```
Debian GNU/Linux 13.4 (trixie)
Linux [ДАННЫЕ УДАЛЕНЫ] 6.12.85+deb13-amd64 #1 SMP PREEMPT_DYNAMIC Debian 6.12.85-1 (2026-04-30) x86_64
1 vCPU (Xeon Gold 6148), MemTotal 2021220 kB, swap 0
/dev/vda2 ext4 30G, used ~1G
boot: BIOS/GRUB PC, нет UEFI, GRUB без пароля, диск не зашифрован
```
`dpkg -l` — 309 пакетов. `dpkg -V` — только:
```
missing     /var/cache/apt/archives
missing     /var/cache/apt/archives/partial
```
`dpkg --audit` — пусто.

## Учётные записи / shadow
- `/etc/passwd`: реальный shell/пароль только `root`; остальные системные (`nologin`/`false`/`sync`). UID 0 только root.
- `/etc/shadow`: `root:[ДАННЫЕ УДАЛЕНЫ]...` (SHA-512crypt, 5000 rounds), остальные `*`/`!*`.
- `/etc/group`: обычные системные группы, членств в sudo нет.
- `/etc/sudoers` отсутствует, `sudo` не установлен.
- `/root/.ssh` — пустой каталог 700; authorized_keys не найдены по всей ФС (кроме комментариев в sshd_config).
- `getcap -r /` — пусто.
- SUID/SGID — стандартный набор Debian (su, passwd, mount, umount, chsh, chfn, gpasswd, newgrp, crontab, chage, expiry, unix_chkpwd, dotlockfile, ssh-keysign, dbus-daemon-launch-helper).

## Sysctl / AppArmor / PAM / монтирования
```
kernel.dmesg_restrict = 1
kernel.kptr_restrict = 0
kernel.yama.ptrace_scope = 0
fs.protected_hardlinks = 1
fs.protected_symlinks = 1
kernel.unprivileged_bpf_disabled = 2
```
- AppArmor: module loaded, 105 profiles loaded, 6 enforce (man, lsb_release, man_filter, man_groff, nvidia_modprobe, nvidia_modprobe//kmod), 23 complain; профиля sshd нет.
- PAM common-auth: `auth [success=1 default=ignore] pam_unix.so nullok` + pam_deny + pam_permit; faillock не подключён.
- login.defs: `ENCRYPT_METHOD YESCRYPT`, `PASS_MAX_DAYS 99999`, `PASS_MIN_DAYS 0`, `PASS_WARN_AGE 7`, `UID_MIN 1000`.
- `/tmp` tmpfs `rw,nosuid,nodev` (без noexec); `/dev/shm` tmpfs `rw,nosuid,nodev` (без noexec); `/` ext4 `rw,relatime,errors=remount-ro`.

## Чистые проверки (нет следов бэкдоров)
- Нет custom unit-файлов в `/etc/systemd/system` (только стандартные symlink'и); masked: cryptdisks-early, cryptdisks, hwclock, x11-common.
- Cron: `/etc/crontab` стандартный; `/etc/cron.d` только `e2scrub_all`; `/etc/cron.daily` apt-compat, dpkg, logrotate, man-db; `/etc/cron.hourly/monthly/yearly` пусто; root crontab пуст.
- Timers: apt-daily, apt-daily-upgrade, dpkg-db-backup, e2scrub_all, fstrim, logrotate, man-db, systemd-tmpfiles-clean — стандартные.
- Нет `/etc/ld.so.preload`; `/etc/ld.so.conf.d` — `libc.conf`, `x86_64-linux-gnu.conf`.
- `/usr/local/bin`, `/usr/local/sbin`, `/opt`, `/srv`, `/home` — пусто; в `/usr/local/share` только CA-сертификаты.
- `/var/log/installer` и `/var/log/private` — пусто.
- Модули ядра — стандартные Debian (tcp_diag, inet_diag, intel_rapl, nfit, crypto, qxl, virtio_balloon, virtio_net, virtio_blk, virtio_rng, ext4, drm, usbhid и т.д.).
- Initrd: стандартный набор, кастомных hooks/scripts нет; `bochs` в `/etc/initramfs-tools/modules`.
- Нет deleted-open файлов у процессов; нет файлов с подозрительными ключами/скриптами (grep по authorized_keys, curl, wget, base64 -d, bash -i, /dev/tcp, nc -e, socat, LD_PRELOAD и т.п.).

## Финальная проверка «файлы вне пакетов dpkg»
После исключения `__pycache__`, `/usr/share`, `/usr/lib/firmware`, `/usr/lib/modules`, `/usr/lib/locale`, `/usr/local/share/ca-certificates`, стандартных conffile'ов и runtime-состояния в `/etc` и `/var` остались только ожидаемые служебные файлы:
```
/var/lib/emacsen-common/state/package/installed/dictionaries-common
/var/lib/emacsen-common/state/package/installed/emacsen-common
/var/lib/grub/ucf/grub.previous
/var/lib/ispell/american.compat
/var/lib/ispell/american.hash
/var/lib/ispell/american.remove
/var/lib/ispell/british.compat
/var/lib/ispell/british.hash
/var/lib/ispell/british.remove
/var/lib/man-db/auto-update
/var/lib/python/python3.13_installed
/var/lib/shells.state
/var/.updated
```
Никаких посторонних бинарников, скриптов, ключей или конфигов в списке нет.
