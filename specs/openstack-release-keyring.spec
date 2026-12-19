%global commit b148afda4c4e4fe868ed91801679d633141abd55
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global commitdate 20261218
%global base_name release-keyring

Name:    openstack-release-keyring
Version: 0^%{commitdate}git%{shortcommit}
Release: %autorelease
Summary: Keyring of OpenStack release signing keys

License: Apache-2.0
URL:     https://github.com/openstack/releases
Source0: %{url}/archive/%{commit}/releases-%{shortcommit}.tar.gz

BuildArch:     noarch
BuildRequires: gnupg2

%description
OpenPGP keys used by OpenStack infrastructure to sign release tarballs,
one key per release cycle, as published on https://releases.openstack.org/.

%prep
%autosetup -n releases-%{commit} -p1


%build
# Each key file has gpg --list-sigs output ahead of the armoured block;
# gpg --import skips it.
gpg --homedir "$(mktemp -d)" --options /dev/null --no-default-keyring \
    --keyring ./%{base_name}.kbx --import ./doc/source/static/0x*.txt
# Armoured export for %%openpgpverify, which can't read a keybox
gpg --homedir "$(mktemp -d)" --options /dev/null --no-default-keyring \
    --keyring ./%{base_name}.kbx --armor --export > %{base_name}.asc


%install
install -m644 -p -D %{base_name}.asc %{buildroot}%{_datadir}/%{name}/%{base_name}.asc
install -d %{buildroot}%{_datadir}/%{name}/keys
install -m644 -p doc/source/static/0x*.txt %{buildroot}%{_datadir}/%{name}/keys/

install -d %{buildroot}%{_rpmmacrodir}
echo '%%openstack_release_keyring %{_datadir}/%{name}/%{base_name}.asc' \
    > %{buildroot}%{_rpmmacrodir}/macros.%{name}


%files
%license LICENSE
%dir %{_datadir}/%{name}/
%dir %{_datadir}/%{name}/keys/
%{_datadir}/%{name}/%{base_name}.asc
%{_datadir}/%{name}/keys/0x*.txt
%{_rpmmacrodir}/macros.%{name}


%changelog
%autochangelog
