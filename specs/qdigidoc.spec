# Tool for managing estonian ID card and provide fully qualified digital
# signature for users of Estonian ID card.
# Limited support is also available for ID Cards of Latvia and Finland.
%global upstream_name qdigidoc4

Name:           qdigidoc
Version:        4.11.2
Release:        2%{?dist}
Summary:        Estonian digital signature and encryption application
# qdigidoc and bundled libcdoc: LGPL-2.1-or-later
# bundled qtsingleapplication: BSD-3-Clause
# embedded Roboto fonts: Apache-2.0
License:        LGPL-2.1-or-later AND BSD-3-Clause AND Apache-2.0
URL:            https://github.com/open-eid/DigiDoc4-Client
Source0:        %{url}/releases/download/v%{version}/%{upstream_name}-%{version}.tar.gz
# Configuration and trust lists that the build would otherwise download;
# regenerate with ./update-sandbox-patch.sh <source archive>
Patch0:         sandbox.patch
# Fix build against OpenSSL 4
# https://github.com/open-eid/libcdoc/pull/143
# https://github.com/open-eid/DigiDoc4-Client/pull/1478
Patch1:         openssl4-compat.patch
# Make the KDE service menu work with Dolphin 6
Patch2:         kde-servicemenu.patch
# https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
# Dependency flatbuffers already not available on x86
ExcludeArch:    %{ix86}

BuildRequires:  make
BuildRequires:  cmake >= 3.22
BuildRequires:  gcc-c++
BuildRequires:  desktop-file-utils
BuildRequires:  appstream
BuildRequires:  gettext
BuildRequires:  libdigidocpp-devel >= 4.5.1
BuildRequires:  flatbuffers-compiler
BuildRequires:  openldap-devel
BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  cmake(Qt6Network)
BuildRequires:  cmake(Qt6PrintSupport)
BuildRequires:  cmake(Qt6SvgWidgets)
BuildRequires:  cmake(Qt6LinguistTools)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(flatbuffers)
BuildRequires:  pkgconfig(libpcsclite) >= 1.7
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(zlib)
Requires:       hicolor-icon-theme
# Dynamically loaded library
Requires:       opensc%{?_isa}
Requires:       pcsc-lite-ccid%{?_isa}

Provides:       digidoc = %{version}-%{release}
# Not packaged separately in Fedora, built statically from client/libcdoc
Provides:       bundled(libcdoc) = 0.5.1
# Compiled from common/qtsingleapplication instead of the system library
Provides:       bundled(qtsingleapplication)

%description
DigiDoc4 Client is an application for digitally signing and encrypting
documents; the software includes functionality to manage Estonian ID-card -
change pin codes, update certificates etc.


%package        nautilus
Summary:        Nautilus extension for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       nautilus-python

%description    nautilus
The %{name}-nautilus package contains the %{name}
extension for the nautilus file manager.

%prep
%autosetup -n %{upstream_name}-%{version} -p1
# Make sure the patched-in files are used and nothing is downloaded
test -f client/eu-lotl.xml -a -f common/config.json

%build
%cmake -DSERVICES_INSTALL_DIR=%{_datadir}/kio/servicemenus
%cmake_build


%install
%cmake_install

%find_lang nautilus-qdigidoc


%check
desktop-file-validate %{buildroot}%{_datadir}/applications/ee.ria.qdigidoc4.desktop
appstreamcli validate --no-net %{buildroot}%{_metainfodir}/ee.ria.qdigidoc4.metainfo.xml


%files
%doc README.md RELEASE-NOTES.md
%license COPYING LICENSE.LGPL
%{_bindir}/qdigidoc4
%{_datadir}/applications/ee.ria.qdigidoc4.desktop
%{_metainfodir}/ee.ria.qdigidoc4.metainfo.xml
%{_datadir}/mime/packages/qdigidoc4.xml
%{_datadir}/icons/hicolor/*/*/*.png
# Symlinks to the hicolor icons; directories co-owned with the Yaru theme
%{_datadir}/icons/Yaru/
%{_mandir}/man1/qdigidoc4.1*
# Directories co-owned with kf6-filesystem
%dir %{_datadir}/kio
%dir %{_datadir}/kio/servicemenus
%{_datadir}/kio/servicemenus/qdigidoc-signer.desktop

%files nautilus -f nautilus-qdigidoc.lang
%{_datadir}/nautilus-python/extensions/nautilus-qdigidoc.py

%changelog
* Mon Dec 21 2026 Dmitri Smirnov <dmitri@smirnov.ee> - 4.11.2-2
- Drop cmake.patch, upstream uses the bundled trust lists when present
- Drop unused TSL.qrc from sandbox.patch, add update-sandbox-patch.sh
- Convert license to SPDX, declare bundled libcdoc and qtsingleapplication
- Fix BuildRequires to match the Qt components used
- Remove obsolete qesteidutil Obsoletes/Provides
- Install KDE service menu where Dolphin 6 finds it
- Validate AppStream metadata in %%check

* Mon Dec 21 2026 Dmitri Smirnov <dmitri@smirnov.ee> - 4.11.2-1
- Upstream release 4.11.2
- Adjust to new top-level directory name in source tarball


* Wed Oct 14 2026 Dmitri Smirnov <dmitri@smirnov.ee> - 4.11.1-2
- Add a patch to fix build against openssl 4 (upstream patches submitted)

* Tue Oct 13 2026 Dmitri Smirnov <dmitri@smirnov.ee> - 4.11.1-1
- Upstream release 4.11.1
- Fix certificate access and bundled libcdoc compilation with OpenSSL 4

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 4.10.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jun 12 2026 Yaakov Selkowitz <yselkowi@redhat.com> - 4.10.0-3
- Rebuilt for openssl 4.0

* Thu Jun 11 2026 Dmitri Smirnov <dmitri@smirnov.ee> - 4.10.0-2
- Switch to ecc keys to fix signing as recommended by upstream devs

* Wed May 27 2026 Dmitri Smirnov <dmitri@smirnov.ee> 4.10.0-1
- Upstream release 4.10.0

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 4.9.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Sat Nov 22 2025 Dmitri Smirnov <dmitri@smirnov.ee> 4.9.1-1
- Upstream release 4.9.1

* Mon Oct 13 2025 Dmitri Smirnov <dmitri@smirnov.ee> 4.8.2-1
- Upstream release 4.8.2

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 4.7.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sun May 11 2025 Germano Massullo <germano.massullo@gmail.com> - 4.7.0-1
- 4.7.0 release
- Moved from tar.gz to tar.xz upstream file and updated Source0
- Removed EL7 and EL8 leftovers
- Moved from Qt5 to Qt6
- Added cmake.patch

* Tue Feb 18 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 4.6.0-6
- Rebuilt for flatbuffers 25.2.10

* Sat Feb 08 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 4.6.0-5
- Rebuilt for flatbuffers 25.1.24

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 4.6.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Sat Jan 04 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 4.6.0-3
- Rebuilt for flatbuffers 24.12.24

* Fri Oct 11 2024 Dmitri Smirnov <dmitri@smirnov.ee> - 4.6.0-2
- Move pre-downloaded files to patch to avoid issues when building 
- Remove pqtch 1251 which is no longer needed

* Wed Oct 09 2024 Dmitri Smirnov <dmitri@smirnov.ee> - 4.6.0-1
- Upstream release 4.6.0

* Wed Sep 04 2024 Miroslav Suchý <msuchy@redhat.com> - 4.5.1-4
- convert license to SPDX

* Sun Jul 21 2024 Germano Massullo <germano.massullo@gmail.com> - 4.5.1-3
- Add Provides: digidoc

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 4.5.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jun 19 2024 Germano Massullo <germano.massullo@gmail.com> - 4.5.1-1
- 4.5.1 release
- some Source files merged into sandbox.patch

* Fri Apr 05 2024 Benjamin A. Beasley <code@musicinmybrain.net> - 4.4.0-6
- Rebuilt for flatbuffers 24.3.25

* Tue Mar 26 2024 Benjamin A. Beasley <code@musicinmybrain.net> - 4.4.0-5
- Rebuilt for flatbuffers 24.3.7

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 4.4.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Mon Jan 22 2024 Fedora Release Engineering <releng@fedoraproject.org> - 4.4.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Aug 23 2023 Dmitri Smirnov <dmitri@smirnov.ee> - 4.4.0-2
- Exclude x86 architecture from builds due to dependencies (flatbuffers) being unavailable on x86

* Mon Aug 21 2023 Dmitri Smirnov <dmitri@smirnov.ee> - 4.4.0-1
- Upstream release 4.4.0

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Mon Jun 12 2023 Dmitri Smirnov <dmitri@smirnov.ee> - 4.3.0-1
- Upstream release 4.3.0

* Fri Feb 10 2023 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.14-1
- Upstream release 4.2.14
- Removed dword_cast.patch - fixed in upstream

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.12-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Fri Sep 16 2022 Germano Massullo <germano.massullo@gmail.com> - 4.2.12-2
- adds dword_cast.patch

* Mon Sep 12 2022 Germano Massullo <germano.massullo@gmail.com> - 4.2.12-1
- 4.2.12 release

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.9-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.9-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Tue Sep 14 2021 Sahana Prasad <sahana@redhat.com> - 4.2.9-2
- Rebuilt with OpenSSL 3.0.0

* Fri Aug 27 2021 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.9-1
- Upstream release 4.2.9

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.8-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Mon Mar 8 2021 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.8-1
- Upstream release 4.2.8

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.7-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Mon Oct 12 2020 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.7-2
- Reinistate sandbox build patch

* Fri Oct 09 2020 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.7-1
- Upstream release 4.2.7

* Sat Aug 01 2020 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.5-4
- Second attempt - Rebuilt for
  https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Wed Jul 29 2020 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.5-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Sun Jun 28 2020 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.5-2
- Update dependency to latest libdigidocpp (3.14.3)

* Fri Jun 26 2020 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.5-1
- Upstream release 4.2.5

* Thu Jan 30 2020 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.4-1
- Upstream release 4.2.4

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Tue Nov 05 2019 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.3-1
- Upstream release 4.2.3

* Tue Aug 06 2019 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.2-4
- Call cmake3 explicitly to fix epel7 build

* Wed Jul 31 2019 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.2-3
- Patch nautilus extension to work with python 3

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Mon Jul 22 2019 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.2-1
- Upstream release 4.2.2

* Fri Jul 19 2019 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.1-1
- Upstream release 4.2.1

* Sat Feb 02 2019 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Dec 28 2018 Germano Massullo <germano@germanomassullo.org> - 4.2.0-4
- added Provides: qesteidutil

* Tue Dec 11 2018 Germano Massullo <germano@germanomassullo.org> - 4.2.0-3
- adding obsoletes: qesteidutil for F30

* Tue Dec 04 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.0-2
- Add proper provides and obsoletes

* Tue Dec 04 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 4.2.0-1
- Upstream release 4.2.0

* Mon Nov 19 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 4.1.0-1
- Upstream release 4.1.0

* Thu Oct 04 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 4.0.0-4
- Use the officially provided zip pack
- Update static resource files

* Mon Jun 25 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 4.0.0-3
- Add instructions on how to obtain the tarball
- Re-pack the sources tarball with ones obtained from VCS.

* Mon Jun 18 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 4.0.0-2
- Add a patch for sanbox compilation

* Wed Jun 13 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 4.0.0-1
- Update sources to the 4.0.0 release
- Add a patch to workaround the Qt 5.11 compatibility

* Sun Jun 03 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 0.6.0-3
- Update sources to the latest one

* Thu May 03 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 0.6.0-2
- Remove filetype bindings and icons to avoid conflict with DigiDoc3

* Tue May 01 2018 Dmitri Smirnov <dmitri@smirnov.ee> - 0.6.0-1
- Initial packaging of 0.6.0 beta
