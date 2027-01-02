Name:           virtnbdbackup
Version:        2.58
Release:        1%{?dist}
Summary:        Backup utility for libvirt
License:        GPL-3.0-or-later
URL:            https://github.com/abbbi/%{name}
Source0:        https://github.com/abbbi/%{name}/releases/download/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  findutils, sed
BuildRequires:  python3-devel
BuildRequires:  python3-libnbd >= 1.5.5
Requires:       nbdkit-python-plugin
Requires:       nbdkit-server
Requires:       openssh-clients
Requires:       python3-libnbd >= 1.5.5
Requires:       qemu-img

%description
Backup utility for libvirt, using the latest changed block tracking features.
Create online, thin provisioned full and incremental or differential backups
of your kvm/qemu virtual machines.

%prep
%autosetup

# move nbdkit plugin from bindir (also see install)
sed -i 's@{installDir}\(/{pluginFileName}\)@%{_datadir}\1@' libvirtnbdbackup/map/requirements.py

# remove unneeeded shebangs from modules
find libvirtnbdbackup -type f -name \*.py -exec sed -i '1{/^#!/d}' '{}' +

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files libvirtnbdbackup

mkdir %{buildroot}%{_datadir}
mv %{buildroot}%{_bindir}/virtnbd-nbdkit-plugin %{buildroot}%{_datadir}
chmod -x %{buildroot}%{_datadir}/virtnbd-nbdkit-plugin

mkdir -p %{buildroot}%{_mandir}/man1
install -p -m 0644 man/*.1 %{buildroot}%{_mandir}/man1

%check
%pyproject_check_import

%files -f %{pyproject_files}
%doc README.md Changelog
%license LICENSE
%{_datadir}/virtnbd*
%{_bindir}/virtnbd*
%{_mandir}/man1/virtnbd*

%changelog
* Fri Jan 01 2027 Chris Adams <linux@cmadams.net> 2.58-1
- new version

* Mon Dec 28 2026 Chris Adams <linux@cmadams.net> 2.57-1
- new version

* Tue Dec 01 2026 Chris Adams <linux@cmadams.net> 2.55-1
- new version

* Sun Nov 29 2026 Chris Adams <linux@cmadams.net> 2.54-1
- new version

* Tue Sep 08 2026 Chris Adams <linux@cmadams.net> 2.53-1
- new version

* Mon Aug 31 2026 Chris Adams <linux@cmadams.net> 2.50-1
- new version

* Tue Aug 11 2026 Chris Adams <linux@cmadams.net> 2.49-1
- new version

* Fri Jul 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.47-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Mon Jul 06 2026 Chris Adams <linux@cmadams.net> 2.47-1
- new version

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 2.46-2
- Rebuilt for Python 3.15

* Sat Mar 21 2026 Chris Adams <linux@cmadams.net> 2.46-1
- new version

* Tue Mar 17 2026 Chris Adams <linux@cmadams.net> 2.45-1
- new version
- spec file tweaks

* Sun Oct 19 2025 Chris Adams <linux@cmadams.net> 2.38-1
- new version

* Mon Feb 24 2025 Chris Adams <linux@cmadams.net> 2.21-1
- initial package
