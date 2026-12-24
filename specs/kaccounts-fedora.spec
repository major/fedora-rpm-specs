Name:           kaccounts-fedora
Version:        0.4.0
Release:        1%{?dist}
Summary:        Fedora account for KDE Online Accounts with automatic Kerberos login

License:        (LGPL-2.1-only OR LGPL-3.0-only) AND CC0-1.0 AND LicenseRef-Fedora-Logos
# The source also has the CMake build files and the packaging files
SourceLicense:  (LGPL-2.1-only OR LGPL-3.0-only) AND BSD-2-Clause AND CC0-1.0 AND MIT AND LicenseRef-Fedora-Logos
URL:            https://forge.fedoraproject.org/kde/kaccounts-fedora
Source0:        %{url}/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  desktop-file-utils
BuildRequires:  extra-cmake-modules >= 6.8
BuildRequires:  gcc-c++
BuildRequires:  gettext
BuildRequires:  kf6-rpm-macros
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(krb5)

BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Concurrent)
BuildRequires:  cmake(Qt6DBus)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Network)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6Test)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  cmake(Qt6Xml)

BuildRequires:  cmake(KF6CoreAddons) >= 6.8
BuildRequires:  cmake(KF6I18n) >= 6.8
BuildRequires:  cmake(KF6Notifications) >= 6.8
BuildRequires:  cmake(KAccounts6)
BuildRequires:  cmake(AccountsQt6)
BuildRequires:  cmake(SignOnQt6)
BuildRequires:  cmake(Qt6Keychain)

# The KCM, the kded module that loads the daemon plugin, and signond
Requires:       kaccounts-integration-qt6%{?_isa}
# Keeps the stored password in KWallet instead of the signond database
Requires:       signon-kwallet-extension%{?_isa}
# Ships the FEDORAPROJECT.ORG realm, the KDC proxy and the FAST armor setup
Requires:       fedora-packager-kerberos
Requires:       krb5-libs%{?_isa}
Requires:       kf6-kirigami%{?_isa}
Requires:       qt6-qtdeclarative%{?_isa}
Recommends:     krb5-workstation
Recommends:     sssd-kcm
# Install it by default wherever KDE Online Accounts is installed
Supplements:    kaccounts-integration-qt6%{?_isa}

%description
Adds a Fedora account type to Online Accounts in System Settings. After you
log in once, a KAccounts daemon plugin running in kded keeps a Kerberos
ticket for <user>@FEDORAPROJECT.ORG in your credential cache and renews it
in the background, so fedpkg, koji, bodhi and friends work without running
kinit by hand. The password is kept in KWallet through signond.

Accounts with two-factor authentication are supported: the ticket is renewed
without any code for as long as the server allows (a week on Fedora), and
after that a notification asks for a new one-time code. Optionally, and only
if you choose it, the authenticator secret can be kept in the wallet so codes
are generated on the computer and no notification is needed.

%prep
%autosetup -C -p1

%conf
%cmake_kf6 -DBUILD_TESTING=ON

%build
%cmake_build

%install
%cmake_install
%find_lang %{name}

%check
desktop-file-validate %{buildroot}%{_kf6_datadir}/applications/org.kde.kaccounts-fedora-settings.desktop
appstream-util validate-relax --nonet %{buildroot}%{_kf6_metainfodir}/org.kde.kaccounts-fedora-settings.metainfo.xml
%ctest

%files -f %{name}.lang
%license LICENSES/LGPL-2.1-only.txt LICENSES/LGPL-3.0-only.txt
%license LICENSES/LicenseRef-KDE-Accepted-LGPL.txt LICENSES/CC0-1.0.txt
%license LICENSES/LicenseRef-Fedora-Logos.txt
%doc README.md docs
%{_kf6_bindir}/kaccounts-fedora-settings
%{_kf6_datadir}/applications/org.kde.kaccounts-fedora-settings.desktop
%{_kf6_metainfodir}/org.kde.kaccounts-fedora-settings.metainfo.xml
%{_kf6_datadir}/icons/hicolor/scalable/apps/kaccounts-fedora.svg
%dir %{_qt6_plugindir}/kaccounts
%dir %{_qt6_plugindir}/kaccounts/ui
%{_qt6_plugindir}/kaccounts/ui/kaccounts_plugin_fedora.so
%{_qt6_plugindir}/kaccounts/daemonplugins/kaccounts_fedora_daemon.so
%dir %{_datadir}/accounts/providers/kde
%{_datadir}/accounts/providers/kde/fedora.provider
%{_kf6_datadir}/knotifications6/kaccounts-fedora.notifyrc
%{_kf6_datadir}/qlogging-categories6/kaccounts-fedora.categories

%changelog
* Thu Dec 24 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.4.0-1
- Show the current one-time code made from the authenticator secret, with a
  countdown and a copy button
- Show the code or password notification again after it is closed, every 1 to
  20 minutes and after waking from sleep, configurable in the settings window
- Show the ticket status in an information box

* Wed Dec 23 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.3.3-1
- Ship the Fedora logo instead of using the one from fedora-logos, which derivatives
  replace with their own
- Updated Latvian translation

* Tue Dec 22 2026 Packit <hello@packit.dev> - 0.3.2-1
- Update to version 0.3.2
- Resolves: rhbz#2605116

* Wed Dec 16 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.3.1-1
- Do not open KWallet at login when there is no Fedora account (rhbz#2599795)

* Wed Dec 16 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.3.0-1
- Show the ticket status in Fedora Account Settings with a Renew Now button
- Notify when the ticket expired because the Kerberos server could not be reached
- Update the Catalan, English (United Kingdom), French, Georgian, German and Turkish translations

* Mon Dec 14 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.5-3
- Add SourceLicense to cover the build files as well

* Mon Dec 14 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.5-2
- Drop the license header from the spec, spec files are MIT by default
- Drop BSD-2-Clause from License, it only covers the build files
- Supplement kaccounts-integration-qt6 so it is installed by default
- Use autosetup -C and run cmake in the conf section

* Mon Dec 14 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.5-1
- Add French translation

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.4-1
- Add AppStream metadata for the settings window
- Clearer English and Turkish texts
- Add German and British English translations

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.3-4
- Also own the kaccounts plugin folder itself

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.3-3
- Use only SPDX licenses Fedora accepts in the License field

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.3-2
- Own the provider and UI plugin folders, they come from kaccounts-providers

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.3-1
- Move the project to Fedora Forge and translations to Fedora Weblate
- Always package the translations, with files ready for all common languages

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.2-1
- Show the two-factor state in the settings window as plain text, the accent
  colored box could look like an error

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.1-1
- Add Fedora Account Settings to change the password and the two-factor setup
- Open the settings from Fedora notifications
- Always ask for a 24 hour ticket renewable for 7 days
- Filter known rpmlint false positives
- Use the authenticator secret in the wallet as the only switch for generated codes
- Prepare all texts for translation, build with --with translations to package them
- Drop the intltool build dependency

* Sat Dec 12 2026 Onuralp SEZER <thunderbirdtr@fedoraproject.org> - 0.2.0-1
- Port to Qt 6 and KAccounts 6
- Log in with libkrb5 instead of piping the password into kinit
- Renew the Kerberos ticket in the background from kded
- Support two-factor accounts with ticket renewal and a notification for new codes
- Optional automatic one-time codes from an authenticator secret kept in the wallet
- Delete the stored password when the account is removed
