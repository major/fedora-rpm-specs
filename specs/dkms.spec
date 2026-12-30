Summary:        Dynamic Kernel Module Support Framework
Name:           dkms
Version:        3.5.3
Release:        %autorelease
License:        GPL-2.0-or-later
URL:            https://github.com/dkms-project/%{name}

BuildArch:      noarch

Source0:        %{url}/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  make
BuildRequires:  systemd-rpm-macros

Requires:       coreutils
Requires:       cpio
Requires:       elfutils-libelf-devel
Requires:       file
Requires:       findutils
Requires:       gawk
Requires:       gcc
Requires:       grep
Requires:       gzip
Requires:       kmod
Requires:       make
Requires:       patch
# ps, for --rpm_safe_upgrade:
Requires:       procps-ng
Requires:       sed
Requires:       tar
Requires:       which

Requires:       (kernel-64k-devel-matched if kernel-64k-core)
Requires:       (kernel-debug-devel-matched if kernel-debug-core)
Requires:       (kernel-devel-matched if kernel-core)
# RT kernel has no matched:
Requires:       (kernel-rt-devel if kernel-rt-core)
Requires:       (kernel-rt-debug-devel if kernel-rt-debug-core)

%if 0%{?rhel} && 0%{?rhel} < 10
%{?systemd_requires}
%else
%{?systemd_ordering}
%endif

Recommends:     openssl

%description
This package contains the framework for the Dynamic Kernel Module Support (DKMS)
method for installing module RPMS as originally developed by Dell.

%package rpm-macros
Summary:        RPM macros for DKMS kernel module packages

%description rpm-macros
This package contains the RPM macros for the scriptlets of packages shipping
kernel module sources built through DKMS.

%prep
%autosetup -p1

%install
make install-redhat \
    SBIN=%{_bindir} \
    DESTDIR=%{buildroot}

sed -i \
    -e 's/# modprobe_on_install.*/modprobe_on_install="true"/g' \
    -e 's/# post_transaction.*/post_transaction="dracut --regenerate-all --force"/g' \
    %{buildroot}%{_sysconfdir}/%{name}/framework.conf

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service
# The triggers do not run if dkms is erased along with the module packages:
if [ $1 -eq 0 ]; then
    dkms post_transaction || :
fi

%postun
%systemd_postun %{name}.service

# Run post_transaction once, after the %%posttrans of the kernel packages:
%transfiletriggerin -- %{_usrsrc}
dkms post_transaction || :

%transfiletriggerpostun -- %{_usrsrc}
dkms post_transaction || :

%files
%license COPYING
%doc README.md images
%{_prefix}/lib/%{name}
%{_prefix}/lib/kernel/install.d/40-%{name}.install
%{_mandir}/man8/dkms.8*
%{_bindir}/%{name}
%{_sharedstatedir}/%{name}
%dir %{_sysconfdir}/%{name}
%config(noreplace) %{_sysconfdir}/%{name}/framework.conf
%dir %{_sysconfdir}/%{name}/framework.conf.d
%{_datadir}/bash-completion/completions/%{name}
%{_datadir}/zsh/site-functions/_%{name}
%{_unitdir}/%{name}.service

%files rpm-macros
%{_rpmmacrodir}/macros.%{name}

%changelog
%autochangelog
