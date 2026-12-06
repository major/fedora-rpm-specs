Name:           systemd-boot
Version:        263~rc2
Release:        %autorelease
Summary:        UEFI boot manager

License:        LGPL-2.1-or-later
URL:            https://systemd.io

%global source_rpm_name systemd-boot-unsigned-%{efi_arch}
%global source_rpm_version %(rpm -q --qf '%%{VERSION}-%%{RELEASE}' %{source_rpm_name} | sed 's/.*not installed/unknown/')

# Note: this package just signs an existing binary that was provided by
# %%source_rpm_name. This package should be rebuilt whenever %%source_rpm_name
# is updated or rebuilt in a way that is relevant for the boot loader.
#
# This way we don't need to duplicate the build dependencies and logic
# that is provided by the main systemd package.

BuildRequires:  %{source_rpm_name} = %{version}
BuildRequires:  pesign

ExclusiveArch:  %efi

%global _description %{expand:
systemd-boot (short: sd-boot) is a simple UEFI boot manager. It provides a
graphical menu to select the entry to boot and an editor for the kernel command
line. systemd-boot supports systems with UEFI firmware only.

This package contains the signed version that works with SecureBoot.}

%description %_description

%package signed-%{efi_arch}
Summary:        %{summary}
BuildArch:      noarch

Provides: systemd-boot-signed = %version-%release
Provides: systemd-boot-signed%{_isa} = %version-%release
Provides: systemd-boot-%{efi_arch} = %version-%release
Obsoletes: systemd-boot-%{efi_arch} < 263~rc1
Provides: bundled(%{source_rpm_name}) = %{source_rpm_version}

%description signed-%{efi_arch} %_description

Built from %{source_rpm_name}-%{source_rpm_version}.

%build
if [[ "%{source_rpm_version}" = "unknown" ]]; then
   echo "%{source_rpm_version} is not installed, refusing build"
   exit 1
fi

%install
mkdir -p %{buildroot}%{_prefix}/lib/systemd/boot/efi
%pesign -s -i %{_prefix}/lib/systemd/boot/efi/systemd-boot%{efi_arch}.efi -o %{buildroot}%{_prefix}/lib/systemd/boot/efi/systemd-boot%{efi_arch}.efi.signed

install -m0644 -Dt %{buildroot}%{_licensedir}/%{name}-signed-%{efi_arch}/ %{_licensedir}/%{source_rpm_name}/LICENSE.LGPL2.1

%files signed-%{efi_arch}
%license %{_licensedir}/%{name}-signed-%{efi_arch}/
%dir %{_prefix}/lib/systemd
%dir %{_prefix}/lib/systemd/boot
%dir %{_prefix}/lib/systemd/boot/efi
%attr(0644,-,-) %{_prefix}/lib/systemd/boot/efi/systemd-boot%{efi_arch}.efi.signed

%changelog
%autochangelog
