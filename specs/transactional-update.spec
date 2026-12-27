%global somajor 8

%global econf_minver 0.8.6

Name:           transactional-update
Version:        6.2.2
Release:        1%{?dist}
Summary:        Transactional Updates with btrfs and snapshots

License:        GPL-2.0-or-later and LGPL-2.1-or-later
URL:            https://github.com/openSUSE/transactional-update
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

# All patches listed below are from https://github.com/openSUSE/transactional-update/pull/179 except Patch0007: https://github.com/openSUSE/transactional-update/pull/184
# Only bind mount /var/lib/ca-certificates if it exists (it does not on Fedora)
Patch0001:      0001-Only-bind-mount-var-lib-ca-certificates-if-it-exists.patch
# Do not assume the .snapshots subvolume lives below "@"
Patch0002:      0002-Do-not-assume-the-snapshots-subvol-lives-below-at.patch
# Report files that can not be synced instead of aborting with a core dump
Patch0003:      0003-sync-etc-state-Report-files-that-can-not-be-synced.patch
# Remove the snapshot a failed "snapper create" leaves behind
Patch0004:      0004-Snapper-Remove-the-snapshot-left-behind-by-a-failed-creation.patch
# Delete directories that were deleted in the old snapshot, without crashing
Patch0005:      0005-sync-etc-state-Fix-deleting-directories-removed-in-the-old-snapshot.patch
# Find the default BLS entry in the snapshot for kexec when sdbootutil is missing
Patch0006:      0006-Reboot-Find-the-BLS-entry-in-the-snapshot-without-sdbootutil.patch
# Make Transaction::getBindDir() public so that the libdnf5 plugin can run
# package scriptlets in tukit's mount namespace
Patch0007:      0007-Make-Transaction-getBindDir-public.patch


BuildRequires:  autoconf
BuildRequires:  autoconf-archive
BuildRequires:  automake
BuildRequires:  docbook-style-xsl
BuildRequires:  gcc-c++
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(dracut)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gtk-doc)
BuildRequires:  pkgconfig(libeconf) >= %{econf_minver}
BuildRequires:  pkgconfig(libselinux)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(mount)
BuildRequires:  pkgconfig(rpm) >= 4.15
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(udev)
BuildRequires:  python3dist(lxml)
BuildRequires:  %{_bindir}/bats
BuildRequires:  %{_bindir}/xmllint
BuildRequires:  %{_bindir}/xsltproc
BuildRequires:  %{_bindir}/w3m

%description
transactional-update is a tool to update a system in an atomic
way with btrfs and snapshots.

#--------------------------------------------------------------------

%package -n tukit
Summary:        Tool for doing transactional updates using Btrfs snapshots
License:        GPL-2.0-or-later
Conflicts:      tukit < 6.0.6-2
Requires:       libtukit%{?_isa} = %{version}-%{release}
Requires:       libeconf%{?_isa} >= %{econf_minver}
Requires:       (tukit-snapper-plugin = %{version}-%{release} if snapper)

%description -n tukit
tukit is a simple tool to make changes to a system in an atomic way
with btrfs and snapshots.

%post -n tukit
%systemd_post create-dirs-from-rpmdb.service prepare-nextroot-for-softreboot.service

%preun -n tukit
%systemd_preun create-dirs-from-rpmdb.service prepare-nextroot-for-softreboot.service

%files -n tukit
%license COPYING gpl-2.0.txt
%doc README.md NEWS
%{_sbindir}/tukit
%{_sbindir}/create_dirs_from_rpmdb
%{_unitdir}/create-dirs-from-rpmdb.service
%{_libexecdir}/prepare-nextroot-for-softreboot
%{_unitdir}/prepare-nextroot-for-softreboot.service

#--------------------------------------------------------------------

%package -n tukit-snapper-plugin
Summary:        Snapper plugin for creating r/w /etc subvolumes
License:        GPL-2.0-or-later
Requires:       snapper
Requires:       tukit = %{version}-%{release}
Conflicts:      tukit < 6.0.6-2
BuildArch:      noarch

%description -n tukit-snapper-plugin
This package contains the snapper plugin for creating /etc subvolumes on a
read-only system.

%files -n tukit-snapper-plugin
%license COPYING gpl-2.0.txt
%{_libexecdir}/snapper/plugins/50-etc

#--------------------------------------------------------------------

%package -n tukitd
Summary:        D-Bus based service for transactional updates
License:        GPL-2.0-or-later
Requires:       libtukit%{?_isa} = %{version}-%{release}
Requires:       dbus-common

%description -n tukitd
tukitd is a D-Bus based service interface to make changes to a system
in an atomic way with btrfs and snapshots.

%post -n tukitd
%systemd_post tukitd.service

%preun -n tukitd
%systemd_preun tukitd.service

%postun -n tukitd
%systemd_postun_with_restart tukitd.service

%files -n tukitd
%license COPYING gpl-2.0.txt
%doc README.md NEWS
%{_sbindir}/tukitd
%{_unitdir}/tukitd.service
%{_mandir}/man5/tukit.conf.5*
%{_prefix}/share/dbus-1/system-services/org.opensuse.tukit.service
%{_prefix}/share/dbus-1/system.d/org.opensuse.tukit.conf
%{_prefix}/share/dbus-1/interfaces/org.opensuse.tukit.Snapshot.xml
%{_prefix}/share/dbus-1/interfaces/org.opensuse.tukit.Transaction.xml

#--------------------------------------------------------------------

%package -n dracut-%{name}
Summary:        Dracut module for supporting transactional updates
License:        GPL-2.0-or-later
Supplements:    (tukit and kernel)
Requires:       tukit = %{version}-%{release}

%description -n dracut-%{name}
This package contains the dracut modules for handling early boot aspects
for transactional updates.

%files -n dracut-%{name}
%license COPYING gpl-2.0.txt
%doc README.md NEWS
%dir %{_prefix}/lib/dracut
%dir %{_prefix}/lib/dracut/modules.d
%{_prefix}/lib/dracut/modules.d/50transactional-update/
%{_libexecdir}/transactional-update-sync-etc-state

#--------------------------------------------------------------------

%package -n libtukit
Summary:        Library for doing transactional updates using Btrfs snapshots
License:        GPL-2.0-or-later or LGPL-2.1-or-later
Obsoletes:      tukit-libs < 3.2.0-2
Provides:       tukit-libs = %{version}-%{release}
Provides:       tukit-libs%{?_isa} = %{version}-%{release}
Requires:       btrfs-progs
Requires:       lsof
Requires:       rsync
Requires:       snapper

%description -n libtukit
This package contains the libraries required for programs to do
transactional updates using btrfs snapshots.

%files -n libtukit
%license COPYING gpl-2.0.txt lgpl-2.1.txt
%{_libdir}/libtukit.so.%{somajor}{,.*}

#--------------------------------------------------------------------

%package -n tukit-devel
Summary:        Development files for tukit library
License:        GPL-2.0-or-later or LGPL-2.1-or-later
Requires:       libtukit%{?_isa} = %{version}-%{release}

%description -n tukit-devel
This package contains the files required to develop programs to do
transactional updates using btrfs snapshots.

%files -n tukit-devel
%license COPYING gpl-2.0.txt lgpl-2.1.txt
%{_includedir}/tukit/
%{_libdir}/libtukit.so
%{_libdir}/pkgconfig/tukit.pc

#--------------------------------------------------------------------

%prep
%autosetup -C -p1

# use libexecdir for snapper stuff
find -type f -exec sed -i -e "s|lib/snapper|libexec/snapper|g" {} ';'


%conf
autoreconf -fiv
%configure --disable-static --with-doc


%build
%make_build


%install
%make_install

# Delete libtool cruft
rm -rf %{buildroot}%{_libdir}/*.la

# Delete transactional-update and associated files, as it's SUSE-specific
rm -rf %{buildroot}%{_sbindir}/transactional-update*
rm -rf %{buildroot}%{_sbindir}/tu-rebuild-kdump-initrd
rm -rf %{buildroot}%{_unitdir}/transactional-update*
rm -rf %{buildroot}%{_prefix}%{_sysconfdir}
rm -rf %{buildroot}%{_sysconfdir}
rm -rf %{buildroot}%{_mandir}/man*/transactional-update*
rm -rf %{buildroot}%{_docdir}


%changelog
* Fri Dec 25 2026 Packit <hello@packit.dev> - 6.2.2-1
- Update to version 6.2.2
- Resolves: rhbz#2582049

* Thu Nov 05 2026 Shawn W Dunn <sfalken@kalpadesktop.org> - 6.2.0-2
- Add Patches for compatibility with transactional tooling on Fedora

* Wed Nov 04 2026 Neal Gompa <ngompa@fedoraproject.org> - 6.2.0-1
- Update to version 6.2.0
- Resolves: rhbz#2449148

* Thu Sep 10 2026 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 6.0.6-4
- Rebuilt for libxml-2.5.4

* Fri Jul 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.0.6-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Feb 27 2026 Neal Gompa <ngompa@fedoraproject.org> - 6.0.6-2
- Split snapper plugin into its own subpackage

* Mon Jan 19 2026 Packit <hello@packit.dev> - 6.0.6-1
- Update to version 6.0.6
- Resolves: rhbz#2426852

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Dec 01 2025 Neal Gompa <ngompa@fedoraproject.org> - 6.0.0-1
- Update to 6.0.0

* Wed Nov 12 2025 Neal Gompa <ngompa@fedoraproject.org> - 5.5.1-1
- Update to version 5.5.1 (through Packit)
- Resolves: rhbz#2400376

* Mon Aug 18 2025 Packit <hello@packit.dev> - 5.1.0-1
- Update to version 5.1.0
- Resolves: rhbz#2382301

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.0.6-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Wed Jul 09 2025 Packit <hello@packit.dev> - 5.0.6-1
- Update to version 5.0.6
- Resolves: rhbz#2358241

* Thu Feb 20 2025 Neal Gompa <ngompa@fedoraproject.org> - 5.0.0-1
- Rebase to 5.0.0 (RH#2067019)

* Sun Jan 19 2025 Fedora Release Engineering <releng@fedoraproject.org> - 4.8.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Wed Oct 16 2024 Neal Gompa <ngompa@fedoraproject.org> - 4.8.3-1
- Rebase to 4.8.3

* Fri Jul 26 2024 Miroslav Suchý <msuchy@redhat.com> - 3.6.2-10
- convert license to SPDX

* Sat Jul 20 2024 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Sat Jan 27 2024 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sat Jul 22 2023 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Fri May 19 2023 Petr Pisar <ppisar@redhat.com> - 3.6.2-6
- Rebuild against rpm-4.19 (https://fedoraproject.org/wiki/Changes/RPM-4.19)

* Sat Jan 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Sat Jul 23 2022 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Sun Apr 17 2022 Neal Gompa <ngompa@fedoraproject.org> - 3.6.2-3
- Fix build with GCC 12 (RH#2047043)

* Sat Jan 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Sun Nov 21 2021 Neal Gompa <ngompa@fedoraproject.org> - 3.6.2-1
- Update to 3.6.2 (RH#2025199)

* Sat Nov 13 2021 Neal Gompa <ngompa@fedoraproject.org> - 3.6.1-1
- Update to 3.6.1 (RH#1989208)

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 3.4.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Thu Jul 01 2021 Neal Gompa <ngompa13@gmail.com> - 3.4.0-1
- Update to 3.4.0 (RH#1937546)

* Fri Mar 26 2021 Neal Gompa <ngompa13@gmail.com> - 3.3.0-1
- Update to 3.3.0 (RH#1937546)

* Wed Mar 10 2021 Neal Gompa <ngompa13@gmail.com> - 3.2.1-1
- Update to 3.2.1 (RH#1937546)

* Sun Mar 07 2021 Neal Gompa <ngompa13@gmail.com> - 3.2.0-2
- Rename tukit-libs package to libtukit

* Sun Mar 07 2021 Neal Gompa <ngompa13@gmail.com> - 3.2.0-1
- Update to 3.2.0

* Fri Feb 12 2021 Neal Gompa <ngompa13@gmail.com> - 3.1.2-0.1
- Update to 3.1.2
- Drop upstreamed patches

* Thu Feb 11 2021 Neal Gompa <ngompa13@gmail.com> - 3.1.1-0.1
- Update to 3.1.1
- Add patch to fix tukit within daemons
- Add patch to drop obsolete autotools macro for libtool

* Wed Feb 03 2021 Neal Gompa <ngompa13@gmail.com> - 3.1.0-0.1
- Update to 3.1.0
- Update license tags

* Wed Jan 27 2021 Neal Gompa <ngompa13@gmail.com> - 3.0.0-0.1
- Update to final 3.0 release

* Tue Dec 29 2020 Neal Gompa <ngompa13@gmail.com> - 3.0~git20201223.c43c678-0.2
- Package dracut module and create-dirs-from-rpmdb service

* Wed Dec 23 2020 Neal Gompa <ngompa13@gmail.com> - 3.0~git20201223.c43c678-0.1
- Update to new git snapshot
- Drop upstreamed patch
- Add missing runtime dependencies

* Wed Dec 23 2020 Neal Gompa <ngompa13@gmail.com> - 3.0~git20201214.373f611-0.1
- Initial packaging
