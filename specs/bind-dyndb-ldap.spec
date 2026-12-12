%define bind_version 9.20.31
# Minimal version of freeipa able to configure bind 9.20
%define freeipa_version 4.13.7

# There's no 389-ds for i686
ExcludeArch:    i686

Name:           bind-dyndb-ldap
Version:        13.0.1
Release:        %autorelease
Summary:        LDAP back-end plug-in for BIND

Group:          System Environment/Libraries
License:        MPL-2.0
URL:            https://codeberg.org/freeipa/bind-dyndb-ldap/tags
Source0:        https://codeberg.org/freeipa/bind-dyndb-ldap/archive/%{version}.tar.gz

BuildRoot:      %{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)

BuildRequires:  bind-devel >= %{bind_version}
BuildRequires:  krb5-devel
BuildRequires:  openldap-devel
BuildRequires:  libuuid-devel
BuildRequires:  make, gcc
Requires:       bind >= %{bind_version}
Conflicts:      freeipa < %{freeipa_version}


%description
This package provides an LDAP back-end plug-in for BIND. It features
support for dynamic updates and internal caching, to lift the load
off of your LDAP server.


%prep
%setup -q -n %{name}


%build
%make_build


%install
%make_install
mkdir -m 770 -p %{buildroot}/%{_localstatedir}/named/dyndb-ldap


%clean
rm -rf %{buildroot}


%post
IPA_LOGGING_CONF="/etc/named/ipa-logging-ext.conf"
if [ $1 -gt 1 ] && grep -q '^\s*category delegation-only' "$IPA_LOGGING_CONF" 2>/dev/null; then
# bind 9.20 won't start with this present, comment it out.
  sed -i.rpmsave -e 's/^\s*category delegation-only\s.*/# & # rpm: not supported in 9.20/' "$IPA_LOGGING_CONF"
fi


%files
%defattr(-,root,root,-)
%doc README.md LICENSE
%dir %attr(770, root, named) %{_localstatedir}/named/dyndb-ldap
%{_libdir}/bind/ldap.so


%changelog
%autochangelog
