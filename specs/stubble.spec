%global commit 55691bad5da0754df23cb001e7f2dd1d3f560ef7
%global commitdate 20261129
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# This builds an UEFI binary, not a Linux ELF binary, disable distro cflags and debug pkg
%undefine _auto_set_build_flags
%global debug_package %{nil}

Name:           stubble
Version:        0.0~%{commitdate}git%{shortcommit}
Release:        7%{?dist}
Summary:        UEFI kernel boot stub with auto-DTB selection
License:        LGPL-2.1-or-later
URL:            https://github.com/ubuntu/%{name}
Source0:        %{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz
Patch1:         0001-Makefile-Add-fPIC-to-CFLAGS.patch
BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  python3-pyelftools
# For stubble-finddtbs script
Requires:       python3-libfdt
# Upstream stubble only supports these architectures
ExclusiveArch:  aarch64 riscv64 x86_64

%description
A minimal UEFI kernel boot stub that serves a single purpose:

Loading machine specific device trees embedded within a kernel image.

stubble is compatible with systemd-stub(7) and ukify(1).


%prep
%autosetup -C -p1


%build
%make_build PREFIX=/usr


%install
%make_install PREFIX=/usr
# Remove this systemd ukify copy
rm ${RPM_BUILD_ROOT}%{_bindir}/stubblify
# Install the finddtbs.py script for kernel.spec to find the DTBs
install -p -m 755 hwids/finddtbs.py ${RPM_BUILD_ROOT}%{_bindir}/%{name}-finddtbs


%files
%license LICENSE.LGPL2.1
%doc README.md
%{_bindir}/%{name}-finddtbs
%{_prefix}/lib/%{name}/
%{_datadir}/%{name}/


%changelog
* Wed Dec 02 2026 Hans de Goede <johannes.goede@oss.qualcomm.com> - 0.0~20261129git55691ba-7)
- Sync with upstream for new hwids
- Also build for x86_64 and riscv64
- Package stubble-finddtbs script

* Thu Sep 24 2026 Hans de Goede <johannes.goede@oss.qualcomm.com> - 0.0~20260922git138aba8-6)
- Sync with upstream for new hwids

* Fri Jul 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.0~20260320git765b1f3-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Tue Apr  7 2026 Hans de Goede <johannes.goede@oss.qualcomm.com> - 0.0~20260320git765b1f3-4
- Sync with upstream for new hwids (rhbz#2455189)

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.0~20251118gitb5e720e-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Sun Jan 11 2026 Hans de Goede <johannes.goede@oss.qualcomm.com> - 0.0~20251118gitb5e720e-2
- Use %%{url} for Source0
- Use %%{arm64} for ExclusiveArch
- Use 1 line per BuildRequires

* Sun Dec 14 2025 Hans de Goede <johannes.goede@oss.qualcomm.com> - 0.0~20251118gitb5e720e-1
- Move the git snapshot date + hash to the version field
- Use %%undefine _auto_set_build_flags, %%make_build, %%make_install
- Add trailing slash after stubble directory listings in %%files

* Sat Dec 13 2025 Hans de Goede <johannes.goede@oss.qualcomm.com> - 0.0-2.20251118gitb5e720e
- Add ExclusiveArch: aarch64

* Sat Dec 13 2025 Hans de Goede <johannes.goede@oss.qualcomm.com> - 0.0-1.20251118gitb5e720e
- Initial Fedora stubble package
