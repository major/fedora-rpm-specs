# Fedora spec file for php-iliaal-phpser
# without SCL compatibility from
#
# remirepo spec file for php-iliaal-phpser
#
# SPDX-FileCopyrightText:  Copyright 2026 Remi Collet
# SPDX-License-Identifier: CECILL-2.1
# http://www.cecill.info/licences/Licence_CeCILL_V2-en.txt
#
# Please, preserve the changelog entries
#

%bcond_without      tests

%global ext_name     phpser
%global gh_owner     iliaal
%global gh_project   %{ext_name}
%global pie_vend     %{gh_owner}
%global pie_proj     %{gh_project}
%global ini_name     40-%{ext_name}.ini
%global forgeurl     https://github.com/%{gh_owner}/%{gh_project}
%global tag          %{version}

Name:          php-%{pie_vend}-%{pie_proj}
Summary:       PHP serialization extension
License:       BSD-3-Clause
Version:       0.11.0
Release:       3%{?dist}
%forgemeta
URL:           %{forgeurl}
Source0:       %{forgesource}

Patch0:        upstream.patch

ExcludeArch:   %{ix86}

BuildRequires: make
BuildRequires: gcc
BuildRequires: php-devel >= 8.2

Requires:      php(zend-abi) = %{php_zend_api}
Requires:      php(api) = %{php_core_api}

# Extension
Provides:      php-%{ext_name}                  = %{version}
Provides:      php-%{ext_name}%{?_isa}          = %{version}
# PIE
Provides:      php-pie(%{pie_vend}/%{pie_proj}) = %{version}


%description
A PHP serialization extension in C, targeting read-heavy cache workloads
where decode time matters more than encode time or payload size.


%package devel
Summary:       %{name} developer files (header)
Requires:      %{name}%{?_isa} = %{version}-%{release}
Requires:      php-devel%{?_isa}
Provides:      php-%{ext_name}-devel = %{version}-%{release}
Provides:      php-%{ext_name}-devel%{?_isa} = %{version}-%{release}

%description devel
These are the files needed to compile programs using %{name}.


%prep
%forgesetup
%patch -P0 -p1

# Sanity check, really often broken
extver=$(sed -n '/#define PHP_PHPSER_VERSION/{s/.* "//;s/".*$//;p}' php_phpser.h)
if test "x${extver}" != "x%{version}"; then
   : Error: Upstream extension version is ${extver}, expecting %{version}.
   exit 1
fi

# Drop in the bit of configuration
cat << 'EOF' | tee %{ini_name}
; Enable '%{summary}' extension module
extension = %{ext_name}

; Configuration
;phpser.session_key =
;phpser.key =
EOF


%build
%{__phpize}
sed -e 's/INSTALL_ROOT/DESTDIR/' -i build/Makefile.global

%configure \
    --with-php-config=%{__phpconfig} \
    --with-libdir=%{_lib} \
    --enable-phpser

%make_build


%install
%make_install
install -D -m 644 %{ini_name} %{buildroot}%{php_inidir}/%{ini_name}


%check
# See https://github.com/iliaal/phpser/issues/98
rm tests/295-stack-limit-session.phpt

: Minimal load test
%{__php} --no-php-ini \
    --define extension=%{buildroot}%{php_extdir}/%{ext_name}.so \
    --modules | grep '^%{ext_name}$'

%if %{with tests}
: Upstream test suite
TEST_PHP_ARGS="-n -d extension=%{buildroot}%{php_extdir}/%{ext_name}.so" \
%{__php} -n run-tests.php -q --show-diff
%endif


%files
%license LICENSE
%doc composer.json
%doc *.md

%config(noreplace) %{php_inidir}/%{ini_name}
%{php_extdir}/%{ext_name}.so


%files devel
%{php_incldir}/ext/%{ext_name}


%changelog
* Tue Dec 08 2026 Remi Collet <remi@remirepo.net> - 0.11.0-3
- Rebuild for https://fedoraproject.org/wiki/Changes/php86

* Thu Dec  3 2026 Remi Collet <remi@remirepo.net> - 0.11.0-2
- add upstream patch for https://github.com/iliaal/phpser/issues/98

* Tue Nov 24 2026 Remi Collet <remi@remirepo.net> - 0.11.0-1
- new package
- add upstream patch for https://github.com/iliaal/phpser/issues/89
