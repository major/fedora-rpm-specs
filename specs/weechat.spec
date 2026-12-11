%global __provides_exclude_from ^%{_libdir}/weechat/plugins/.*$

Name:      weechat
Version:   4.10.5
Release:   %autorelease
Summary:   Portable, fast, light and extensible IRC client
Group:     Applications/Communications
URL:       http://weechat.org
License:   GPL-3.0-only

Source:    https://weechat.org/files/src/%{name}-%{version}.tar.xz
Source1:   https://weechat.org/files/src/%{name}-%{version}.tar.xz.asc
Source2:   https://keys.openpgp.org/vks/v1/by-fingerprint/A9AB5AB778FA5C3522FD0378F82F4B16DEC408F8

Patch:     https://github.com/weechat/weechat/commit/deeda0fe3e7e4ff6dcbc0f5ac979845576bd6c67.patch

BuildRequires: asciidoctor
BuildRequires: ca-certificates
BuildRequires: cjson-devel
BuildRequires: cmake
BuildRequires: cpputest-devel
BuildRequires: enchant2-devel
BuildRequires: gcc
BuildRequires: gettext
BuildRequires: glibc-langpack-en
BuildRequires: gnutls-devel
BuildRequires: guile30-devel
BuildRequires: libcurl-devel
BuildRequires: libgcrypt-devel
BuildRequires: libzstd-devel
BuildRequires: lua-devel
BuildRequires: ncurses-devel
BuildRequires: openpgpverify
BuildRequires: perl-devel
BuildRequires: perl-ExtUtils-Embed
%ifnarch %{ix86}
BuildRequires: php-embedded
BuildRequires: php-devel
%endif
BuildRequires: pkgconfig
BuildRequires: python3-devel
BuildRequires: ruby
BuildRequires: ruby-devel
BuildRequires: tcl-devel
%ifnarch %{ix86}
BuildRequires: uriparser-devel
%endif
BuildRequires: zlib-devel

Requires:      hicolor-icon-theme

%global _description %{expand:
WeeChat (Wee Enhanced Environment for Chat) is a portable, fast, light and
extensible IRC client. Everything can be done with a keyboard.
It is customizable and extensible with scripts.}

%description %{_description}

%package devel
Summary: Development files for weechat
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: pkgconfig

%description devel %{_description}

This package contains include files and pc file for weechat.

%package php
Summary: PHP plugin for weechat
Requires: %{name}%{?_isa} = %{version}-%{release}

%description php %{_description}

This package provides the PHP plugin for weechat.

%prep
%{openpgpverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%autosetup -p1 -n %{name}-%{version}


%build
%cmake \
  -DLIBDIR=%{_libdir} \
  -DENABLE_ENCHANT=ON \
%ifarch %{ix86}
  -DENABLE_PHP=OFF \
%endif
  -DENABLE_TESTS=ON \
  -DENABLE_DOC=ON \
%ifarch %{ix86}
  -DENABLE_DOC_INCOMPLETE=ON \
%endif
  -DENABLE_MAN=ON \
  %{nil}
%cmake_build


%install
%cmake_install

%find_lang %name


%check
%ctest --verbose


%files -f %{name}.lang
%doc AUTHORS.md CHANGELOG.md CONTRIBUTING.md
%doc README.md UPGRADING.md
%license COPYING
%{_bindir}/%{name}-curses
%{_bindir}/%{name}
%{_bindir}/%{name}-headless
%dir %{_libdir}/%{name}
%dir %{_libdir}/%{name}/plugins
%{_libdir}/%{name}/plugins/alias.so
%{_libdir}/%{name}/plugins/buflist.so
%{_libdir}/%{name}/plugins/charset.so
%{_libdir}/%{name}/plugins/exec.so
%{_libdir}/%{name}/plugins/fifo.so
%{_libdir}/%{name}/plugins/fset.so
%{_libdir}/%{name}/plugins/guile.so
%{_libdir}/%{name}/plugins/irc.so
%{_libdir}/%{name}/plugins/logger.so
%{_libdir}/%{name}/plugins/lua.so
%{_libdir}/%{name}/plugins/perl.so
%{_libdir}/%{name}/plugins/python.so
%{_libdir}/%{name}/plugins/relay.so
%{_libdir}/%{name}/plugins/ruby.so
%{_libdir}/%{name}/plugins/script.so
%{_libdir}/%{name}/plugins/spell.so
%{_libdir}/%{name}/plugins/tcl.so
%{_libdir}/%{name}/plugins/trigger.so
%{_libdir}/%{name}/plugins/typing.so
%{_libdir}/%{name}/plugins/xfer.so
%{_datadir}/icons/hicolor/32x32/apps/%{name}.png
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/128x128/apps/%{name}.png
%{_datadir}/icons/hicolor/16x16/apps/%{name}.png
%{_datadir}/icons/hicolor/256x256/apps/%{name}.png
%{_datadir}/icons/hicolor/512x512/apps/%{name}.png
%{_datadir}/icons/hicolor/64x64/apps/%{name}.png
%{_pkgdocdir}/weechat_*.html
%{_mandir}/man1/weechat.1*
%{_mandir}/*/man1/weechat.1*
%{_mandir}/man1/%{name}-headless.1*
%{_mandir}/*/man1/%{name}-headless.1*

%files devel
%dir %{_includedir}/%{name}
%{_includedir}/%{name}/weechat-plugin.h
%{_libdir}/pkgconfig/*.pc

%ifnarch %{ix86}
%files php
%{_libdir}/%{name}/plugins/php.so
%endif

%changelog
%autochangelog
