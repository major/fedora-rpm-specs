%global upstream_version 11.0.0-rc.1

Name:           kmscon
Version:        11.0.0~rc.1
Release:        %autorelease
Summary:        Linux KMS/DRM based virtual Console Emulator
# MIT for the source code, and OFL-1.1 for the unifont font.
License:        MIT and OFL-1.1
URL:            https://github.com/kmscon/kmscon/
Source:         %{url}/archive/v%{upstream_version}/%{name}-%{upstream_version}.tar.gz

%global rust_arrayvec_ver 0.7.9
%global rust_memchr_ver 2.8.4
%global rust_smallvec_ver 1.16.6
%global rust_toml_span_ver 0.7.2
%global rust_unicode_width_ver 0.2.3
%global rust_vte_ver 0.15.0

# Rust crates
Source10:       https://crates.io/api/v1/crates/arrayvec/%{rust_arrayvec_ver}/download#/arrayvec-%{rust_arrayvec_ver}.tar.gz
Source11:       https://crates.io/api/v1/crates/memchr/%{rust_memchr_ver}/download#/memchr-%{rust_memchr_ver}.tar.gz
Source12:       https://crates.io/api/v1/crates/smallvec/%{rust_smallvec_ver}/download#/smallvec-%{rust_smallvec_ver}.tar.gz
Source13:       https://crates.io/api/v1/crates/toml-span/%{rust_toml_span_ver}/download#/toml-span-%{rust_toml_span_ver}.tar.gz
Source14:       https://crates.io/api/v1/crates/unicode-width/%{rust_unicode_width_ver}/download#/unicode-width-%{rust_unicode_width_ver}.tar.gz
Source15:       https://crates.io/api/v1/crates/vte/%{rust_vte_ver}/download#/vte-%{rust_vte_ver}.tar.gz

BuildRequires:  cargo
BuildRequires:  check-devel
BuildRequires:  docbook-style-xsl
BuildRequires:  gcc
BuildRequires:  google-noto-sans-mono-fonts
BuildRequires:  meson >= 1.11.0
BuildRequires:  ncurses
BuildRequires:  pam-devel
BuildRequires:  pkg-config
BuildRequires:  systemd-rpm-macros
BuildRequires:  xsltproc
BuildRequires:  xz
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(fontconfig) >= 2.16.0
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(libudev) >= 172
BuildRequires:  pkgconfig(pango)
BuildRequires:  pkgconfig(pangoft2)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(xkbcommon) >= 0.5.0
BuildRequires:  pkgconfig(zlib)
Recommends:     (kmscon-freetype if freetype)

%description
Kmscon is a simple terminal emulator based on linux kernel mode setting (KMS).
It is an attempt to replace the in-kernel VT implementation with a userspace
console.

%package freetype
Summary: This adds freetype support to kmscon
Requires: %{name}%{?_isa} = %{version}-%{release}
# Prefer to install the default monospace font for kmscon to use
Recommends: default-fonts-core-mono

%description freetype
This package provide the freetype plugin to kmscon
mod-freetype.so

%package gl
Summary: This adds opengl support to kmscon
Requires: %{name}%{?_isa} = %{version}-%{release}

%description gl
This package provides 2 plugins for kmscon:
mod-drm3d.so
mod-gltex.so

%prep
%autosetup -n %{name}-%{upstream_version} -p1
mkdir subprojects/packagecache/
cp %{SOURCE10} subprojects/packagecache/
cp %{SOURCE11} subprojects/packagecache/
cp %{SOURCE12} subprojects/packagecache/
cp %{SOURCE13} subprojects/packagecache/
cp %{SOURCE14} subprojects/packagecache/
cp %{SOURCE15} subprojects/packagecache/

%conf
%meson -Dvideo_fbdev=disabled -Dlibseat=disabled -Dsystemd-ask-password=disabled -Ddracut=disabled

%build
%meson_build

%install
%meson_install

%check
%meson_test

%post
%systemd_post kmscon.service
%systemd_post kmsconvt@.service

%preun
%systemd_preun kmscon.service
%systemd_preun kmsconvt@.service

%postun
%systemd_postun kmscon.service
%systemd_postun kmsconvt@.service

%files
%license COPYING
%{_bindir}/%{name}
%{_bindir}/kmscon-launch-gui
%{_libdir}/kmscon/mod-unifont.so
%{_libdir}/kmscon/mod-psf.so
%{_mandir}/man1/kmscon.1*
%{_mandir}/man5/kmscon.toml.5*
%{_unitdir}/kmscon.service
%{_unitdir}/kmsconvt@.service
%{_prefix}/lib/pam.d/%{name}-lock
%config /etc/kmscon/kmscon.toml.example
%{_datadir}/terminfo/k/kmscon

%files freetype
%{_libdir}/kmscon/mod-freetype.so

%files gl
%{_libdir}/kmscon/mod-drm3d.so
%{_libdir}/kmscon/mod-gltex.so

%changelog
%autochangelog

