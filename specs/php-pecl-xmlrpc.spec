# Fedora spec file for php-pecl-xmlrpc
# Without SCL compatibility, from
#
# remirepo spec file for php-pecl-xmlrpc
#
# SPDX-FileCopyrightText:  Copyright 2020-2026 Remi Collet
# SPDX-License-Identifier: CECILL-2.1
# http://www.cecill.info/licences/Licence_CeCILL_V2-en.txt
#
# Please, preserve the changelog entries
#

%bcond_without      tests

%global pecl_name   xmlrpc
%global upver       1.0.0
%global rcver       RC3
%global rclower     rc3
# After 20-xml
%global ini_name    30-%{pecl_name}.ini

# Github forge
%global gh_vend      php
%global gh_proj      pecl-networking-xmlrpc
%global forgeurl     https://github.com/%{gh_vend}/%{gh_proj}
%global tag          %{pecl_name}-%{upver}%{?rcver}

Name:           php-pecl-%{pecl_name}
Summary:        Functions to write XML-RPC servers and clients
# Extension is PHP
# Library is MIT
License:        PHP-3.01 AND MIT
Version:        %{upver}%{?rclower:~%{rclower}}
Release:        21%{?dist}
%forgemeta
URL:            %{forgeurl}
Source0:        %{forgesource}

Patch0:         %{pecl_name}-tests.patch
Patch1:         %{pecl_name}-pr7.patch

ExcludeArch:    %{ix86}

BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  php-devel >= 8.0
BuildRequires:  php-xml

Requires:       php(zend-abi) = %{php_zend_api}
Requires:       php(api) = %{php_core_api}
Requires:       php-xml%{?_isa}

# Set epoch so 1:1.0 > 0:8.0
Obsoletes:      php-%{pecl_name}               < 8.0.0
Provides:       php-%{pecl_name}               = 1:%{version}
Provides:       php-%{pecl_name}%{?_isa}       = 1:%{version}
Provides:       php-pecl(%{pecl_name})         = %{version}
Provides:       php-pecl(%{pecl_name})%{?_isa} = %{version}


%description
This extension provides functions to write XML-RPC servers and clients.

You can find more information about XML-RPC at http://www.xmlrpc.com/,
and more documentation on this extension and its functions at
https://www.php.net/xmlrpc.

The extension is unbundled from php-src as of PHP 8.0.0, because the underlying
libxmlrpc has obviously been abandoned. It is recommended to reevaluate using
this extension.


%prep
%forgesetup

%patch -P0 -p1 -b .up
%patch -P1 -p1 -b .pr7

# Check version as upstream often forget to update this
extver=$(sed -n '/#define PHP_XMLRPC_VERSION/{s/.* "//;s/".*$//;p}' php_xmlrpc.h)
if test "x${extver}" != "x%{upver}%{?rcver}%{?gh_date:-dev}"; then
   : Error: Upstream RECODE version is ${extver}, expecting %{upver}%{?rcver}%{?gh_date:-dev}.
   exit 1
fi

# Create configuration file
cat << 'EOF' | tee %{ini_name}
; Enable "%{pecl_name}" extension module
extension=%{pecl_name}
EOF


%build
peclconf() {
%configure \
    --with-xmlrpc \
    --with-php-config=$1
}

%{__phpize}

peclconf %{__phpconfig}
make %{?_smp_mflags}


%install
# Install the extension
make install INSTALL_ROOT=%{buildroot}
install -D -m 644 %{ini_name} %{buildroot}%{php_inidir}/%{ini_name}


%check
: Minimal load test
%{__php} --no-php-ini \
    --define extension=xml \
    --define extension=%{buildroot}%{php_extdir}/%{pecl_name}.so \
    --modules | grep '^%{pecl_name}$'

%if %{with tests}
: Run upstream test suite
TEST_PHP_ARGS="-n -d extension=xml -d extension=%{buildroot}%{php_extdir}/%{pecl_name}.so" \
%{__php} -n run-tests.php -q --show-diff
%endif



%files
%license LICENSE
%license libxmlrpc/COPYING

%config(noreplace) %{php_inidir}/%{ini_name}
%{php_extdir}/%{pecl_name}.so


%changelog
* Tue Dec 08 2026 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-21
- Rebuild for https://fedoraproject.org/wiki/Changes/php86
- fix build with PHP 8.6.0 using patch from
  https://github.com/php/pecl-networking-xmlrpc/pull/7

* Thu Sep 10 2026 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 1.0.0~rc3-20
- Rebuilt for libxml-2.5.4

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-19
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Mar 20 2026 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-11
- drop pear/pecl dependency
- sources from github

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-17
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Sep 18 2025 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-16
- rebuild for https://fedoraproject.org/wiki/Changes/php85
- re-license spec file to CECILL-2.1

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-15
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-14
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Mon Oct 14 2024 Remi Collet <remi@fedoraproject.org> - 1.0.0~rc3-13
- rebuild for https://fedoraproject.org/wiki/Changes/php84

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-12
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Tue Apr 16 2024 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-11
- drop 32-bit support
  https://fedoraproject.org/wiki/Changes/php_no_32_bit

* Mon Jan 29 2024 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-10
- adapt tests for new libxml

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Tue Oct 03 2023 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-8
- rebuild for https://fedoraproject.org/wiki/Changes/php83

* Thu Aug 24 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-7
- build out of sources tree and fix FTBFS

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Apr 20 2023 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-5
- use SPDX license ID

* Wed Oct 05 2022 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-4
- rebuild for https://fedoraproject.org/wiki/Changes/php82
- add upstream patch for PHP 8.2

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Mon Dec  6 2021 Remi Collet <remi@remirepo.net> - 1.0.0~rc3-1
- update to 1.0.0RC3 (beta)

* Thu Oct 28 2021 Remi Collet <remi@remirepo.net> - 1.0.0~rc2-4
- rebuild for https://fedoraproject.org/wiki/Changes/php81
- add upstream patch for PHP 8.1

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0~rc2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Sat Mar  6 2021 Remi Collet <remi@remirepo.net> - 1.0.0~rc2-2
- clean for Fedora review

* Fri Jan 15 2021 Remi Collet <remi@remirepo.net> - 1.0.0~rc2-1
- update to 1.0.0RC2 (beta)

* Tue Jan  5 2021 Remi Collet <remi@remirepo.net> - 1.0.0~rc1-1
- update to 1.0.0RC1 (beta)

* Wed Sep 30 2020 Remi Collet <remi@remirepo.net> - 1.0.0~DEV.20200602-4
- rebuild for PHP 8.0.0RC1

* Wed Sep  2 2020 Remi Collet <remi@remirepo.net> - 1.0.0~DEV.20200202-3
- rebuild for PHP 8.0.0beta3

* Wed Aug  5 2020 Remi Collet <remi@remirepo.net> - 1.0.0~DEV.20200202-2
- rebuild for 8.0.0beta1

* Tue Jun  2 2020 Remi Collet <remi@remirepo.net> - 1.0.0~DEV.20200202-1
- initial package, version 1.0.0-dev
