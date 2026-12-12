%bcond efi_apps 0
%bcond check    1

%if 0%{?fedora}

%ifarch aarch64
%bcond efi_apps 1
%define efiarch aa64
BuildRequires:  rust-std-static-aarch64-unknown-uefi
%endif

%ifarch x86_64
%bcond efi_apps 1
%define efiarch x64
BuildRequires:  rust-std-static-x86_64-unknown-uefi
%endif

%endif

Name:           virt-firmware-rs
Version:        26.12
Release:        %autorelease
Summary:        Tools for EFI and virtual machine firmware

SourceLicense:  MIT
License:        %{shrink:
((MIT OR Apache-2.0) AND Unicode-DFS-2016) AND
(0BSD OR MIT OR Apache-2.0) AND
(Apache-2.0) AND
(Apache-2.0 OR MIT) AND
(Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND
(BSD-2-Clause OR Apache-2.0 OR MIT) AND
(BSD-3-Clause) AND
(MIT) AND
(MIT OR Apache-2.0) AND
(MIT OR Zlib OR Apache-2.0) AND
(MPL-2.0) AND
(Unlicense OR MIT)
}

URL:            https://gitlab.com/kraxel/virt-firmware-rs
Source:         https://gitlab.com/kraxel/%{name}/-/archive/v%{version}/%{name}-v%{version}.tar.gz

ExclusiveArch:  x86_64 aarch64 riscv64
BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  pkgconfig(libudev)

%description
A collection of tools to deal with efi and virtual machine
firmware.  This package has linux tools.

%if %{with efi_apps}

%package -n %{name}-%{efiarch}
BuildArch:      noarch
Summary:        %{summary}

%description -n %{name}-%{efiarch}
A collection of tools to deal with efi and virtual machine
firmware.  This package has EFI applications for %{efiarch}.

%endif # build_efi_apps

%prep
%autosetup -n %{name}-v%{version} -p1
# drop unused packages from workspace to reduce dependencies.
sed -i Cargo.toml -e '/experimental/d'
sed -i Cargo.toml -e '/mefisto/d'
%if %{without efi_apps}
sed -i Cargo.toml -e '/efi-apps/d'
%endif

%generate_buildrequires
%cargo_generate_buildrequires -f std,json,pem,udev,authenticode

%build
%cargo_prep
%cargo_build -- --package virtfw-efi-tools --features eficms,udev
%cargo_build -- --package virtfw-efi-tools --features eficms
%cargo_build -- --package virtfw-efi-tools --features udev
%cargo_build -- --package virtfw-efi-tools
%cargo_build -- --package virtfw-igvm-tools --features authenticode
%cargo_build -- --package virtfw-varstore --features std,json
%cargo_build -- --package virtfw-clapgen
%if %{with efi_apps}
%cargo_build -- --package virtfw-efi-apps --target $(uname -m)-unknown-uefi
%endif
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
# efi-tools + igvm-tools
install -d %{buildroot}%{_bindir}
install -v -m 755 target/rpm/generate-boot-csv %{buildroot}%{_bindir}
install -v -m 755 target/rpm/list-sb-vars %{buildroot}%{_bindir}
install -v -m 755 target/rpm/enroll-sb-vars %{buildroot}%{_bindir}
install -v -m 755 target/rpm/check-sb-signature %{buildroot}%{_bindir}
install -v -m 755 target/rpm/mini-bootcfg %{buildroot}%{_bindir}
install -v -m 755 target/rpm/virt-fw-vars-setup %{buildroot}%{_bindir}
install -v -m 755 target/rpm/uefi-boot-menu %{buildroot}%{_bindir}/uefi-boot-menu-rs
install -v -m 755 target/rpm/dump-ecit %{buildroot}%{_bindir}
install -v -m 755 target/rpm/igvm-inspect %{buildroot}%{_bindir}
install -v -m 755 target/rpm/igvm-wrap %{buildroot}%{_bindir}
install -v -m 755 target/rpm/igvm-update %{buildroot}%{_bindir}
%if %{with efi_apps}
# efi-apps
install -d %{buildroot}%{_datadir}/%{name}/%{efiarch}
install -v -m 644 target/*-unknown-uefi/rpm/*.efi %{buildroot}%{_datadir}/%{name}/%{efiarch}
%endif
# rename readme files
for dir in efi-apps efi-tools igvm-tools; do
    cp -v ${dir}/README.md README.${dir}.md
done
# man pages
mkdir -p %{buildroot}%{_mandir}/man1
mkdir -p %{buildroot}/etc/bash_completion.d
for app in virt-fw-vars-setup; do
    %{buildroot}%{_bindir}/${app} --manpage > %{buildroot}%{_mandir}/man1/${app}.1
done
for app in \
    check-sb-signature enroll-sb-vars generate-boot-csv \
    list-sb-vars mini-bootcfg uefi-boot-menu \
    igvm-elfis igvm-inspect igvm-update igvm-wrap \
; do
    target/rpm/virtfw-clapgen --manpage ${app} > %{buildroot}%{_mandir}/man1/${app}.1
    target/rpm/virtfw-clapgen --complete ${app} >> %{buildroot}/etc/bash_completion.d/virt-firmware-rs.bash
done
mv %{buildroot}%{_mandir}/man1/uefi-boot-menu.1 \
   %{buildroot}%{_mandir}/man1/uefi-boot-menu-rs.1

%if %{with check}
%check
%cargo_test -- --package virtfw-libefi
%cargo_test -- --package virtfw-efi-tools --features udev
%cargo_test -- --package virtfw-igvm-tools
%cargo_test -- --package virtfw-varstore
%endif

%files
%license LICENSE LICENSE.dependencies
%doc README.md
%doc README.efi-tools.md
%doc README.igvm-tools.md
%{_bindir}/generate-boot-csv
%{_bindir}/list-sb-vars
%{_bindir}/enroll-sb-vars
%{_bindir}/check-sb-signature
%{_bindir}/mini-bootcfg
%{_bindir}/virt-fw-vars-setup
%{_bindir}/uefi-boot-menu-rs
%{_bindir}/igvm-inspect
%{_bindir}/igvm-wrap
%{_bindir}/igvm-update
%{_bindir}/dump-ecit
%{_mandir}/man1/*
/etc/bash_completion.d/virt-firmware-rs.bash

%if %{with efi_apps}
%files -n %{name}-%{efiarch}
%license LICENSE LICENSE.dependencies
%doc README.efi-apps.md
%dir %{_datadir}/%{name}/%{efiarch}
%{_datadir}/%{name}/%{efiarch}/*.efi
%endif

%changelog
%autochangelog
