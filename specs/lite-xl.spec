%global upstream_ver 2.1.9

Name:		lite-xl
Version: 	2.1.9
Release:	%autorelease
Summary:	A lightweight text editor written in Lua

License:	MIT and OFL
URL:		https://lite-xl.com/
Source0:	https://github.com/lite-xl/lite-xl/archive/refs/tags/v%{upstream_ver}/%{name}-%{upstream_ver}.tar.gz

Patch0:	lua_assert.patch
Patch1:	lite-xl-2.1.9-lua-5.5.patch

BuildRequires:	gcc
BuildRequires:	meson
BuildRequires:	(pkgconfig(lua) >= 5.4 with pkgconfig(lua) < 5.6)
BuildRequires:	pkgconfig(libpcre2-8)
BuildRequires:	pkgconfig(freetype2)
BuildRequires:	pkgconfig(sdl3)
BuildRequires:	desktop-file-utils

ExcludeArch:	%{ix86}

%description
A lightweight, simple, fast, feature-filled, and extremely
extensible text editor written in C, and Lua.

%prep
%autosetup -n %{name}-%{upstream_ver} -p1

%build
%meson -Darch_tuple=%{_arch}-linux -Duse_system_lua=true
%meson_build

%install
%meson_install

%check
%meson_test
desktop-file-validate %{buildroot}%{_datadir}/applications/org.lite_xl.lite_xl.desktop

%files
%license LICENSE
%license %{_docdir}/%{name}/licenses.md
%doc README.md changelog.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_datadir}/icons/hicolor
%{_datadir}/applications/org.lite_xl.lite_xl.desktop
%{_datadir}/metainfo/org.lite_xl.lite_xl.appdata.xml

%changelog
%autochangelog
