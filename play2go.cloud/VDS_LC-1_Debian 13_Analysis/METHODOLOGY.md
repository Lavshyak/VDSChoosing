# Методика воспроизведения проверок

Дата аудита: 2026-12-17. Все проверки на сервере выполнялись **в режиме read-only**: конфигурация, пакеты, сервисы и файлы не изменялись. Единственное временное изменение — каталоги `/tmp/aptlists` и `/tmp/aptcache` для изолированной симуляции обновлений; после проверки они удалены.

> Конфиденциальные значения (IP, hostname, MAC, хэш) в репозитории заменены на `[ДАННЫЕ УДАЛЕНЫ]`. Для реального запуска подставьте их через переменные окружения.

## 0. Подготовка рабочего окружения

В локальном контейнере не было default route, поэтому прямой TCP до SSH недоступен. Использовался HTTP-прокси и Paramiko:

```bash
python3 -m pip install paramiko
export SSH_HOST='[ДАННЫЕ УДАЛЕНЫ]'      # реальный IP сервера
export SSH_USER='root'
export SSH_PASS='...'                   # пароль root (использовался на этапе аудита; не коммитить)
# либо после перевода сервера на ключи:
export SSH_KEY='/path/to/private_key'
export SSH_PROXY_HOST='[ДАННЫЕ УДАЛЕНЫ]'
export SSH_PROXY_PORT='3128'
```

Хелпер: `tools/ssh_run.py` (устанавливает HTTP `CONNECT`-туннель до SSH и выполняет команду; поддерживает `SSH_PASS` и `SSH_KEY`). После hardening пароль отозван, поэтому для повторного запуска используйте `SSH_KEY`.

Проверка подключения и базовых данных:

```bash
python3 tools/ssh_run.py 'id; hostname; uname -a; cat /etc/os-release'
```

Либо передать многострочный скрипт через stdin:

```bash
python3 tools/ssh_run.py <<'EOF'
id
uname -a
EOF
```

## 1. Базовая инвентаризация ОС и ресурсов

Что проверяли: версия ОС/ядра, виртуализация, CPU/RAM/диск, загрузка, время работы.

```bash
python3 tools/ssh_run.py <<'EOF'
cat /etc/os-release
uname -a
hostnamectl 2>/dev/null || true
uptime
nproc
free -h
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS
df -hT
mount | head -50
cat /proc/cmdline
systemd-detect-virt -v
lscpu | head -30
EOF
```

Ожидаемые признаки: Debian 13.4 trixie, KVM, 1 vCPU, ~2 GiB RAM, отсутствие swap, один ext4-раздел.

## 2. Пользователи, пароли, права и sudo

Что проверяли: лишние пользователи/UID 0, пароли, sudo, ключи SSH, группы.

```bash
python3 tools/ssh_run.py <<'EOF'
cat /etc/passwd
cat /etc/group
cat /etc/shadow | cut -d: -f1,2 | sed -E 's/(\$[^$]+\$[^$]+\$).*/\1.../'
awk -F: '$3==0 {print}' /etc/passwd
awk -F: '$2 !~ /^[!*]/ && $2 != "" {print $1, $2}' /etc/shadow
getent group sudo wheel adm 2>/dev/null
command -v sudo || echo "sudo not installed"
ls -la /etc/sudoers /etc/sudoers.d 2>/dev/null || true
ls -la /root /root/.ssh /home 2>/dev/null || true
find / -xdev -name authorized_keys -o -name authorized_keys2 -o -name '.rhosts' -o -name '.shosts' 2>/dev/null
cat /etc/login.defs | grep -E '^(ENCRYPT_METHOD|PASS_|UID_MIN|UID_MAX)'
EOF
```

Что искали: пользователей с shell/паролем кроме root, UID 0, членство в sudo, `authorized_keys`, `PASS_MAX_DAYS`.

## 3. SSH: конфигурация, доступность, брутфорс

Что проверяли: эффективную конфигурацию `sshd`, drop-in файлы, порты, ключи хоста, журнал попыток входа.

```bash
python3 tools/ssh_run.py <<'EOF'
cat /etc/ssh/sshd_config
ls -la /etc/ssh/sshd_config.d
for f in /etc/ssh/sshd_config.d/*; do echo "--- $f"; cat "$f"; done
sshd -T 2>/dev/null | grep -E '^(port|listenaddress|permitrootlogin|passwordauthentication|pubkeyauthentication|permitemptypasswords|kbdinteractiveauthentication|usepam|maxauthtries|logingracetime|maxstartups|x11forwarding|allowtcpforwarding|allowagentforwarding|gatewayports|permittunnel|strictmodes|authorizedkeysfile|subsystem|allowusers|denyusers|allowgroups|denygroups)'
ssh -V 2>&1
stat -c '%n %s %y %z' /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub
for k in /etc/ssh/ssh_host_*_key.pub; do ssh-keygen -lf "$k"; done
journalctl -b --no-pager -u ssh -u sshd-session 2>/dev/null | grep -c 'Failed password' || true
journalctl -b --no-pager 2>/dev/null | grep 'Failed password' | sed -nE 's/.* from ([0-9a-fA-F:.]+) port.*/\1/p' | sort | uniq -c | sort -nr
EOF
```

Дополнительно проверяли открытые порты и отсутствие защиты:

```bash
python3 tools/ssh_run.py <<'EOF'
ss -tulpn
nft list ruleset 2>&1 || true
iptables -S 2>&1 || echo "iptables not installed"
systemctl is-enabled nftables 2>&1; systemctl is-active nftables 2>&1
command -v ufw fail2ban-client 2>&1 || true
grep -RIn 'faillock' /etc/pam.d 2>/dev/null || true
EOF
```

## 4. Процессы, сервисы, cron, автозапуск

Что проверяли: запущенные процессы, systemd-юниты, таймеры, cron, следы автозапуска.

```bash
python3 tools/ssh_run.py <<'EOF'
ps auxwwf
systemctl list-units --type=service --state=running --no-pager
systemctl list-unit-files --state=enabled --no-pager
systemctl list-unit-files --state=masked --no-pager
systemctl list-timers --all --no-pager
find /etc/systemd/system /run/systemd/system /usr/lib/systemd/system -maxdepth 2 -type f -o -type l 2>/dev/null | sort
ls -la /etc/cron.d /etc/cron.daily /etc/cron.hourly /etc/cron.monthly /etc/cron.yearly /var/spool/cron/crontabs 2>/dev/null
cat /etc/crontab
crontab -l 2>&1 || true
EOF
```

Что искали: нестандартные unit-файлы, таймеры, cron-задачи, подозрительные процессы.

## 5. Целостность пакетов и обновления

Что проверяли: состояние dpkg, подмену файлов пакетов, источники apt, историю установки, наличие автообновлений и реально доступные обновления.

```bash
python3 tools/ssh_run.py <<'EOF'
dpkg -l | awk '$1!="ii"'
dpkg --audit
dpkg -V
apt-mark showmanual
cat /etc/apt/sources.list
ls -la /etc/apt/sources.list.d 2>/dev/null
ls -la /var/lib/apt/lists | head -20
ls -la /etc/apt/apt.conf.d
grep -rIl -E 'Unattended-Upgrade|Periodic' /etc/apt/apt.conf.d 2>/dev/null || true
dpkg -l unattended-upgrades 2>&1 | tail -3
zcat /var/log/apt/history.log*.gz 2>/dev/null | tail -100 || tail -100 /var/log/apt/history.log
EOF
```

Изолированная проверка обновлений **без изменения системы** (списки и кэш в `/tmp`, затем удаление):

```bash
python3 tools/ssh_run.py <<'EOF'
set -e
rm -rf /tmp/aptlists /tmp/aptcache
mkdir -p /tmp/aptlists/partial /tmp/aptcache/archives/partial
apt-get -o Dir::State::lists=/tmp/aptlists \
        -o Dir::Cache=/tmp/aptcache \
        -o Dir::Cache::pkgcache= \
        -o Dir::Cache::srcpkgcache= \
        -o Acquire::Languages=none update >/tmp/aptupdate.out 2>&1 || true
echo '=== UPDATE TAIL ==='; tail -20 /tmp/aptupdate.out
echo '=== SIM UPGRADE ==='
apt-get -o Dir::State::lists=/tmp/aptlists -o Dir::Cache=/tmp/aptcache \
        -o Dir::Cache::pkgcache= -o Dir::Cache::srcpkgcache= -s upgrade 2>&1 | sed -n '1,160p'
echo '=== SIM DIST-UPGRADE ==='
apt-get -o Dir::State::lists=/tmp/aptlists -o Dir::Cache=/tmp/aptcache \
        -o Dir::Cache::pkgcache= -o Dir::Cache::srcpkgcache= -s dist-upgrade 2>&1 | tail -40
rm -rf /tmp/aptlists /tmp/aptcache /tmp/aptupdate.out
EOF
```

Проверка доступности зеркала:

```bash
python3 tools/ssh_run.py <<'EOF'
getent hosts deb.debian.org
timeout 10 wget -q --spider -S https://deb.debian.org/debian/dists/trixie/InRelease 2>&1 | head -20
EOF
```

## 6. Файлы вне пакетов dpkg и поиск закладок

Что проверяли: файлы, не принадлежащие пакетам, изменения после установки, подозрительные строки, ключи, SUID/SGID и capabilities.

```bash
python3 tools/ssh_run.py <<'EOF'
cd /
{ find /etc /usr /var /opt /srv /root /home /bin /sbin /lib /lib64 -xdev -type f 2>/dev/null; } | sort > /tmp/allfiles.txt
cat /var/lib/dpkg/info/*.list 2>/dev/null | sort -u > /tmp/pkgfiles.txt
comm -23 /tmp/allfiles.txt /tmp/pkgfiles.txt | grep -vE '__pycache__|^/(usr/share|usr/lib/(firmware|modules|udev/hwdb.bin|locale)|usr/local/share/ca-certificates|etc/(ssl|ca-certificates|alternatives|ld.so.cache|console-setup|apparmor.d|python3|apt/apt.conf.d/00|security/(opasswd|limits.d)|machine-id|\.pwd\.lock|\.updated|adjtime|fstab|gshadow|group|hostname|hosts|hosts.allow|hosts.deny|inputrc|kernel-img.conf|locale.conf|locale.gen|motd|network/interfaces|networks|nsswitch.conf|pam.d/common|passwd|profile|resolv.conf|shadow|shells|subgid|subuid|timezone|environment|issue|issue.net|initramfs-tools/conf.d/resume|initramfs-tools/modules|modules|default/(grub|keyboard|console-setup)|apt/sources.list|apt/listchanges.conf|dpkg/origins/debian|ssh/ssh_host|ssh/sshd_config|ssh/\.sshd_config|ssh/sshd_config.d|udev/rules.d/10-cpu-ram.rules)|var/(log|lib/(systemd|apt|dpkg|ucf|logrotate|polkit-1|dbus|pam|private|misc|dhcpcd|ntp|sudo|AccountsService)|cache|backups|tmp/systemd-private)|root/(\.bashrc|\.profile|\.lesshst))' | head -100
rm -f /tmp/allfiles.txt /tmp/pkgfiles.txt
EOF
```

Поиск файлов с недавним `ctime`/`mtime`, ключей и подозрительных конструкций:

```bash
python3 tools/ssh_run.py <<'EOF'
find /etc /root /usr/local /opt /srv /home /var/spool /var/tmp -xdev -type f -newermt '2026-11-01' -printf '%TY-%Tm-%Td %TH:%TM %p\n' 2>/dev/null | sort | head -100
find / -xdev \( -name authorized_keys -o -name authorized_keys2 -o -name '*.pub' -o -name 'id_rsa' -o -name 'id_ed25519' -o -name 'id_ecdsa' -o -name '*.pem' \) -type f 2>/dev/null | grep -vE '^/usr/(share|lib)/(ca-certificates|ssl|doc|man|locale|zoneinfo|icons|themes|fonts|python|perl|gcc|dpkg|debconf|systemd|bash-completion)'
grep -rInE 'authorized_keys|curl |wget |base64 -d|bash -i|/dev/tcp|nc -e|ncat|socat|chmod \+s|chmod 4755|LD_PRELOAD|nohup|openssl s_client|python3 -c|perl -e' /etc /root /usr/local/bin /usr/local/sbin /opt /home /var/spool /var/tmp 2>/dev/null | grep -vE '^/etc/(ssl|ca-certificates)|/etc/apparmor.d'
find / -xdev -perm /6000 -type f -ls 2>/dev/null
getcap -r / 2>/dev/null || true
EOF
```

Что искали: посторонние бинарники/скрипты/ключи, изменения системных файлов, аномальные SUID/SGID/capabilities.

## 7. PAM, профили, ld.so, kernel modules, initramfs, GRUB

```bash
python3 tools/ssh_run.py <<'EOF'
cat /etc/ld.so.preload 2>&1 || true
ls -la /etc/ld.so.conf.d; cat /etc/ld.so.conf.d/* 2>/dev/null
for f in /etc/profile /etc/profile.d/* /etc/bash.bashrc /etc/environment /root/.bashrc /root/.profile; do echo "--- $f"; cat "$f" 2>/dev/null; done
ls -la /etc/pam.d; grep -RIn . /etc/pam.d/common-* 2>/dev/null
cat /etc/modules
ls -la /etc/modprobe.d; cat /etc/modprobe.d/* 2>/dev/null
lsmod
ls -la /boot
cat /etc/default/grub
cat /boot/grub/grub.cfg | head -120
cat /etc/initramfs-tools/modules
ls -la /etc/initramfs-tools /etc/initramfs-tools/hooks /etc/initramfs-tools/scripts 2>/dev/null
lsinitramfs /boot/initrd.img-$(uname -r) 2>/dev/null | grep -Ev '^(kernel/|lib/modules|usr/lib/modules|lib/x86_64|usr/lib/x86_64|usr/share|etc/udev|etc/ld.so|etc/alternatives|etc/console|etc/terminfo|etc/ssl|etc/ca-cert|etc/pam|etc/security|etc/systemd|etc/modprobe|etc/modules|etc/initramfs|etc/init.d|etc/rc|etc/network|etc/default|etc/ssh|etc/hosts|etc/passwd|etc/group|etc/shadow|etc/gshadow|etc/nsswitch|etc/resolv|etc/fstab|etc/mtab|etc/machine|etc/os-release|etc/debian|etc/localtime|etc/timezone|etc/adjtime|etc/locale|etc/selinux|etc/apparmor|etc/ld.so.cache|etc/ld.so.conf|etc/ld.so.preload|etc/mke2fs|etc/e2fsck|etc/multipath|etc/scsi|etc/vconsole|etc/console-setup|etc/keyboard|etc/kbd|etc/dhcp|etc/init|etc/inittab|etc/issue|etc/motd|etc/modules-load|etc/sysctl|etc/sysfs|etc/udev/rules.d|etc/udev/udev.conf|etc/subuid|etc/subgid|etc/login|etc/securetty|etc/shells|etc/profile|etc/bash|etc/skel|etc/update-motd)' | head -100
EOF
```

Дополнительно проверяли содержимое `/etc` на нестандартные файлы (SSH drop-in, udev, сеть):

```bash
python3 tools/ssh_run.py <<'EOF'
for f in /etc/motd /etc/issue /etc/issue.net /etc/hosts.allow /etc/hosts.deny /etc/shells /etc/environment /etc/adjtime /etc/fstab /etc/network/interfaces; do echo "--- $f"; cat "$f" 2>/dev/null; done
ls -la /etc/udev/rules.d; cat /etc/udev/rules.d/* 2>/dev/null
EOF
```

## 8. Ядро, sysctl, AppArmor, ресурсы и hotplug

```bash
python3 tools/ssh_run.py <<'EOF'
sysctl kernel.dmesg_restrict kernel.kptr_restrict kernel.yama.ptrace_scope fs.protected_hardlinks fs.protected_symlinks kernel.unprivileged_bpf_disabled 2>/dev/null
cat /sys/module/apparmor/parameters/enabled 2>/dev/null
aa-status 2>/dev/null | head -80 || true
cat /sys/devices/system/cpu/possible /sys/devices/system/cpu/present /sys/devices/system/cpu/online /sys/devices/system/cpu/offline
cat /sys/devices/system/memory/block_size_bytes
for d in /sys/devices/system/memory/memory*; do echo -n "$(basename $d): "; cat $d/state 2>/dev/null; done
dmesg | grep -iE 'hotplug|memory:|smpboot|virtio|qemu|tpm|secure|lockdown|apparmor|module|firmware|efi|random|entropy' | head -100
EOF
```

## 9. Сеть, маршрутизация, firewall

```bash
python3 tools/ssh_run.py <<'EOF'
ip addr
ip route
cat /etc/resolv.conf
cat /etc/network/interfaces
ss -tulpn
nft list ruleset 2>&1 || true
iptables -S 2>&1 || true
systemctl is-enabled nftables 2>&1; systemctl is-active nftables 2>&1
EOF
```

## 10. Виртуализация, QEMU Guest Agent, SPICE, консоль

Что проверяли: каналы управления VM, права qemu-ga, разрешённые RPC, наличие SPICE-порта и активных консольных сессий.

```bash
python3 tools/ssh_run.py <<'EOF'
ps auxww | grep -E '[q]emu|[s]pice|[g]uest'
ls -la /dev/virtio-ports /dev/vport* 2>/dev/null
ls -la /sys/class/virtio-ports 2>/dev/null
/usr/sbin/qemu-ga -D 2>&1 | head -80
/usr/sbin/qemu-ga -b help 2>&1 | head -100
strings /usr/sbin/qemu-ga 2>/dev/null | grep -iE 'blacklist|guest-exec|guest-file-open|guest-set-user-password' | head -50
lsof /dev/vport4p1 /dev/vport4p2 2>/dev/null || true
fuser -v /dev/vport4p1 /dev/vport4p2 2>&1 || true
who
w
last -F | head -40
ps -eo pid,ppid,lstart,tty,cmd | grep -E 'login|nano|bash|getty'
ls -la /etc/ssh/.sshd_config.swp /root/.lesshst /root/.local/share/nano 2>/dev/null || true
journalctl -b --no-pager | grep -E 'ROOT LOGIN|session opened for user root|login\[' | tail -40
EOF
```

## 11. Логи и следы прошлых загрузок

```bash
python3 tools/ssh_run.py <<'EOF'
journalctl --list-boots --no-pager
journalctl -b -1 --no-pager 2>/dev/null | tail -100
journalctl -b --no-pager | grep -iE 'error|fail|denied|segfault|oom|panic|audit' | head -100
ls -la /var/log
ls -la /var/log/installer /var/log/private 2>/dev/null || true
EOF
```

## 12. Проверка отсутствия утечек в репозитории

Перед коммитом/передачей репозитория:

```bash
grep -RInE '([0-9]{1,3}\.){3}[0-9]{1,3}|[0-9a-fA-F]{2}(:[0-9a-fA-F]{2}){5}|\$6\$[A-Za-z0-9./]+' .
```

В репозитории должны остаться только технические константы (`0.0.0.0`, `255.255.255.255`, `[::]`) и обозначения алгоритмов; реальные IP, MAC, hostname и хэши заменены на `[ДАННЫЕ УДАЛЕНЫ]`.

## 13. Что намеренно не выполнялось

- Не проводилось активное сканирование сети, эксплуатация уязвимостей и перебор паролей.
- Не изменялись конфигурация, пакеты, сервисы и файлы сервера.
- Не завершалась активная консольная сессия tty1 и не удалялись `.sshd_config.swp`/`.lesshst`.
- Не анализировался гипервизор/панель провайдера — только гостевые артефакты.
