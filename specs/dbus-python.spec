%define srcname dbus_python

Name:    dbus-python
Version: 1.5.1
Release: %autorelease
Summary: D-Bus Python Bindings

License: MIT
URL:     http://www.freedesktop.org/wiki/Software/DBusBindings/
Source0: http://dbus.freedesktop.org/releases/dbus-python/%{srcname}-%{version}.tar.gz
Source1: http://dbus.freedesktop.org/releases/dbus-python/%{srcname}-%{version}.tar.gz.asc
# gpg --keyserver keyring.debian.org --recv-keys 7A073AD1AE694FA25BFF62E5235C099D3EB33076
# gpg --export --export-options export-minimal > gpgkey-7A073AD1AE694FA25BFF62E5235C099D3EB33076.gpg
Source2: gpgkey-7A073AD1AE694FA25BFF62E5235C099D3EB33076.gpg

BuildRequires: openpgpverify
BuildRequires: pkgconfig(dbus-1)
BuildRequires: pkgconfig(glib-2.0)
# for %%check
BuildRequires: dbus-x11
BuildRequires: python3-gobject

BuildRequires: gcc
BuildRequires: meson

%global _description\
D-Bus python bindings for use with python programs.

%description %_description

%package -n python3-dbus
Summary: D-Bus bindings for python3
BuildRequires: python3-devel
BuildRequires: make

%description -n python3-dbus
%{summary}.

%package devel
Summary: Libraries and headers for dbus-python

%description devel
Headers and static libraries for hooking up custom mainloops to the dbus python
bindings.

%prep
%{openpgpverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%autosetup -p1 -n %{srcname}-%{version}
# patchelf is only needed for manylinux wheel, so we can build without it
%pyproject_patch_dependency patchelf:ignore
# see https://github.com/fedora-eln/eln/issues/284 -- wheel is not needed since setuptools 70.1+
%pyproject_patch_dependency wheel:ignore

%generate_buildrequires
%pyproject_buildrequires -p

%build
%meson
%meson_build
%pyproject_wheel

%install
%meson_install
%pyproject_install
%pyproject_save_files -l dbus _dbus_bindings _dbus_glib_bindings
# the wheel reinstalls the header and pkgconfig files
# we only keep the ones installed by %%meson_install
rm -rf %{buildroot}%{_includedir}/python%{python3_version}/%{srcname}
rm -rf %{buildroot}%{python3_sitearch}/.%{srcname}.mesonpy.libs

%check
%meson_test
%pyproject_check_import

%files -n python3-dbus -f %{pyproject_files}
%doc NEWS

%files devel
%doc README doc/API_CHANGES.txt doc/tutorial.txt
%{_includedir}/dbus-1.0/dbus/dbus-python.h
%{_libdir}/pkgconfig/dbus-python.pc

%changelog
%autochangelog
