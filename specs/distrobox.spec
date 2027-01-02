%global debug_package %{nil}

%global forgeurl https://github.com/89luca89/distrobox
%global tag %{version}

Name:    distrobox
Version: 2.0.1
Release: %autorelease
Summary: Another tool for containerized command line environments on Linux

BuildRequires: make
BuildRequires: golang

%forgemeta

License: GPL-3.0-only
URL:     %{forgeurl}
Source0: %{name}-%{version}.tar.gz

Requires:    (podman or %{_bindir}/docker)

Suggests: bash-completions

%description
Use any linux distribution inside your terminal. Distrobox uses podman
or docker to create containers using the linux distribution of your
choice. Created container will be tightly integrated with the host,
allowing to share the HOME directory of the user, external storage,
external usb devices and graphical apps (X11/Wayland) and audio.

This is version 2.0, a complete rewrite in Go. The CLI arguments,
manifest files and config files work exactly as before, so your
scripts and .distrobox folders carry over. The old distrobox-enter,
distrobox-create and other distrobox-* entry points still work as
symlinks or wrapper scripts. To move an old container to the new
layout, run "distrobox migrate <name>", or "distrobox migrate --all".

%prep
%autosetup -n %{name}-%{version}

%build
export CGO_ENABLED=0
export GOFLAGS="-mod=vendor -trimpath"
make build VERSION=%{version}

%install
install -d %{buildroot}%{_bindir} \
           %{buildroot}%{_mandir}/man1 \
           %{buildroot}%{_datadir}/bash-completion/completions \
           %{buildroot}%{_datadir}/zsh/site-functions \
           %{buildroot}%{_datadir}/icons/hicolor/scalable/apps

# Main binary
install -m 0755 bin/%{name} %{buildroot}%{_bindir}/%{name}

# Subcommand symlinks (v1 compatibility)
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-assemble
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-create
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-enter
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-ephemeral
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-generate-entry
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-ls
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-list
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-rm
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-stop
%{__ln_s} %{name} %{buildroot}%{_bindir}/%{name}-upgrade

# Bundled shell scripts (distrobox-init, distrobox-export, distrobox-host-exec)
install -m 0755 internal/inside-distrobox/assets/distrobox-init      %{buildroot}%{_bindir}/distrobox-init
install -m 0755 internal/inside-distrobox/assets/distrobox-export    %{buildroot}%{_bindir}/distrobox-export
install -m 0755 internal/inside-distrobox/assets/distrobox-host-exec %{buildroot}%{_bindir}/distrobox-host-exec

# Man pages
install -m 0644 man/man1/*.1 %{buildroot}%{_mandir}/man1/

# Bash completion
install -m 0644 completions/bash/%{name} %{buildroot}%{_datadir}/bash-completion/completions/%{name}

# Zsh completion
install -m 0644 completions/zsh/_%{name} %{buildroot}%{_datadir}/zsh/site-functions/_%{name}

# Icons - scalable
install -m 0644 icons/terminal-distrobox-icon.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/

# Icons - pixel sizes
for sz in 16 22 24 32 36 48 64 72 96 128 256; do install -d %{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/apps && install -m 0644 icons/hicolor/${sz}x${sz}/apps/terminal-distrobox-icon.png %{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/apps/; done

%check
%{buildroot}%{_bindir}/%{name} --version
%{buildroot}%{_bindir}/%{name}-create --help >/dev/null 2>&1 || exit 1
%{buildroot}%{_bindir}/%{name}-enter --help >/dev/null 2>&1 || exit 1
%{buildroot}%{_bindir}/%{name}-list --help >/dev/null 2>&1 || exit 1
%{buildroot}%{_bindir}/%{name}-rm --help >/dev/null 2>&1 || exit 1
%{buildroot}%{_bindir}/%{name}-stop --help >/dev/null 2>&1 || exit 1

%files
%{_bindir}/%{name}
%{_bindir}/%{name}-assemble
%{_bindir}/%{name}-create
%{_bindir}/%{name}-enter
%{_bindir}/%{name}-ephemeral
%{_bindir}/%{name}-generate-entry
%{_bindir}/%{name}-ls
%{_bindir}/%{name}-list
%{_bindir}/%{name}-rm
%{_bindir}/%{name}-stop
%{_bindir}/%{name}-upgrade
%{_bindir}/%{name}-init
%{_bindir}/%{name}-export
%{_bindir}/%{name}-host-exec
%{_mandir}/man1/%{name}.1.gz
%{_mandir}/man1/%{name}-*.1.gz
%{_datadir}/bash-completion/completions/%{name}
%{_datadir}/zsh/site-functions/_%{name}
%{_datadir}/icons/hicolor/*/apps/terminal-distrobox-icon.*
%license COPYING.md

%changelog
%autochangelog
