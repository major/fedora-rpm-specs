# fedora/remirepo spec file for phpcov
#
# SPDX-FileCopyrightText:  Copyright 2013-2026 Remi Collet
# SPDX-License-Identifier: CECILL-2.1
# http://www.cecill.info/licences/Licence_CeCILL_V2-en.txt
#
# Please, preserve the changelog entries
#

%bcond_without tests


%global gh_owner     sebastianbergmann
%global gh_project   phpcov
%global php_home     %{_datadir}/php
# Packagist
%global pk_vendor    phpunit
%global pk_project   phpcov
# Namespace
%global ns_vendor    SebastianBergmann
%global ns_project   PHPCOV


Name:           %{pk_project}
Version:        13.3.1
Release:        1%{?dist}
Summary:        CLI frontend for PHP_CodeCoverage

License:        BSD-3-Clause
URL:            https://github.com/%{gh_owner}/%{gh_project}
Source0:        %{name}-%{version}.tgz
Source1:        makesrc.sh

# Fix autoload for RPM
Patch0:         %{gh_project}-rpm.patch

BuildArch:      noarch
BuildRequires:  php(language) >= 8.4.1
BuildRequires:  php-fedora-autoloader-devel
%if %{with tests}
BuildRequires:  (php-composer(phpunit/php-code-coverage) >= 14.6.0 with php-composer(phpunit/php-code-coverage) < 15)
BuildRequires:  (php-composer(phpunit/php-file-iterator) >= 7.0.2  with php-composer(phpunit/php-file-iterator) < 8)
BuildRequires:  (php-composer(sebastian/cli-parser)      >= 5.0.1  with php-composer(sebastian/cli-parser)      < 6)
BuildRequires:  (php-composer(sebastian/diff)            >= 9.0.1  with php-composer(sebastian/diff)            < 10)
BuildRequires:  (php-composer(sebastian/version)         >= 7.1.0  with php-composer(sebastian/version)         < 8)
BuildRequires:  php-pecl(Xdebug) >= 3
# from composer.json, require-dev
BuildRequires:  phpunit13 >= 13.4.8
%endif

# from composer.json
#        "php": ">=8.4",
#        "phpunit/php-code-coverage": "^14.6.0",
#        "phpunit/php-file-iterator": "^7.0.2",
#        "sebastian/cli-parser": "^5.0.1",
#        "sebastian/diff": "^9.0.1",
#        "sebastian/version": "^7.1.0"
Requires:       php(language) >= 8.4
Requires:       (php-composer(phpunit/php-code-coverage) >= 14.6.0 with php-composer(phpunit/php-code-coverage) < 15)
Requires:       (php-composer(phpunit/php-file-iterator) >= 7.0.2  with php-composer(phpunit/php-file-iterator) < 8)
Requires:       (php-composer(sebastian/cli-parser)      >= 5.0.1  with php-composer(sebastian/cli-parser)      < 6)
Requires:       (php-composer(sebastian/diff)            >= 9.0.1  with php-composer(sebastian/diff)            < 10)
Requires:       (php-composer(sebastian/version)         >= 7.1.0  with php-composer(sebastian/version)         < 8)
# from phpcompatinfo report for version 4.0.0
# none

Obsoletes:      php-phpunit-phpcov < 4
Provides:       php-phpunit-phpcov = %{version}
Provides:       php-composer(%{pk_vendor}/%{pk_project}) = %{version}


%description
%{pk_project} is a command-line frontend for the PHP_CodeCoverage library.


%prep
%setup -q -n %{gh_project}-%{version}

%patch -P0 -p0 -b .rpm


%build
phpab \
  --template fedora \
  --output   src/autoload.php \
  src

cat << 'EOF' | tee -a src/autoload.php
// Dependencies
\Fedora\Autoloader\Dependencies::required([
    '%{php_home}/PHPUnit13/autoload.php',
    '%{php_home}/%{ns_vendor}/CodeCoverage14/autoload.php',
    '%{php_home}/%{ns_vendor}/FileIterator7/autoload.php',
    '%{php_home}/%{ns_vendor}/CliParser5/autoload.php',
    '%{php_home}/%{ns_vendor}/Diff9/autoload.php',
    '%{php_home}/%{ns_vendor}/Version7/autoload.php',
]);
EOF


%install
mkdir -p   %{buildroot}%{php_home}/%{ns_vendor}
cp -pr src %{buildroot}%{php_home}/%{ns_vendor}/%{ns_project}

install -D -p -m 755 %{pk_project} %{buildroot}%{_bindir}/%{pk_project}


%check
%if %{with tests}
mkdir vendor
ln -s %{buildroot}%{php_home}/%{ns_vendor}/%{ns_project}/autoload.php vendor/autoload.php

# test with hardcoded path in data
rm tests/end-to-end/composer/merge/mismatching-code-coverage-driver-do-not-require.phpt
rm tests/end-to-end/composer/merge/mismatching-git-information-do-not-require.phpt
rm tests/end-to-end/composer/merge/valid-directory-with-text-report.phpt
rm tests/end-to-end/composer/merge/mismatching-php-version-do-not-require.phpt
rm tests/end-to-end/composer/merge/valid-directory-with-text-report-stdout.phpt
rm tests/end-to-end/composer/patch-coverage/valid-arguments-with-valid-path-prefix.phpt
rm tests/end-to-end/composer/patch-coverage/valid-arguments-all-covered.phpt
rm tests/end-to-end/composer/merge/valid-directory-with-html-report-and-file-view.phpt
rm tests/end-to-end/composer/merge/valid-directory-with-html-report-and-class-view.phpt
rm tests/end-to-end/composer/patch-coverage/git-not-available.phpt

ret=0
for cmd in php php84 php85 php86; do
  if which $cmd; then
    $cmd -d xdebug.mode=coverage %{_bindir}/phpunit13 \
       --testsuite end-to-end \
       --do-not-warn-when-php-is-not-configured-for-development || ret=1
  fi
done
exit $ret;
%else
: Test suite skipped
%endif


%files
%license LICENSE
%doc *.md
%doc composer.json
%{php_home}/%{ns_vendor}/%{ns_project}
%{_bindir}/%{pk_project}


%changelog
* Fri Dec  4 2026 Remi Collet <remi@remirepo.net> - 13.3.1-1
- update to 13.3.1

* Fri Dec  4 2026 Remi Collet <remi@remirepo.net> - 13.3.0-1
- update to 13.3.0
- raise dependency on phpunit/php-code-coverage 14.6.0
- raise dependency on sebastian/version 7.1.0

* Tue Nov  3 2026 Remi Collet <remi@remirepo.net> - 13.2.1-1
- update to 13.2.1
- raise dependency on phpunit/php-code-coverage 14.5.0

* Tue Oct  6 2026 Remi Collet <remi@remirepo.net> - 13.2.0-1
- update to 13.2.0
- raise dependency on phpunit/php-code-coverage 14.4.1
- raise dependency on sebastian/version 7.0.1

* Thu Oct  1 2026 Remi Collet <remi@remirepo.net> - 13.1.1-1
- update to 13.1.1
- raise dependency on phpunit/php-code-coverage 14.3.5
- raise dependency on phpunit/php-file-iterator 7.0.2
- raise dependency on sebastian/diff 9.0.1

* Fri Aug  7 2026 Remi Collet <remi@remirepo.net> - 13.1.0-1
- update to 13.1.0
- raise dependency on phpunit/php-code-coverage 14.3
- raise dependency on sebastian/cli-parser 5.0.1
- raise dependency on sebastian/diff 9.0.0

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 13.0.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Sun Apr 19 2026 Remi Collet <remi@remirepo.net> - 13.0.1-1
- update to 13.0.1
- raise dependency on phpunit/php-code-coverage 14.1.3
- raise dependency on sebastian/diff 8.1.0

* Fri Apr  3 2026 Remi Collet <remi@remirepo.net> - 13.0.0-1
- update to 13.0.0
- raise dependency on phpunit/php-code-coverage 14
- drop runtime dependency on phpunit13

* Fri Feb  6 2026 Remi Collet <remi@remirepo.net> - 12.0.0-1
- update to 12.0.0
- raise dependency on PHP 8.4
- raise dependency on phpunit/phpunit 13
- raise dependency on phpunit/php-code-coverage 13
- raise dependency on phpunit/php-file-iterator 7
- raise dependency on sebastian/cli-parser 5
- raise dependency on sebastian/diff 8
- raise dependency on sebastian/version 7

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 11.0.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Tue Dec  2 2025 Remi Collet <remi@remirepo.net> - 11.0.3-1
- update to 11.0.3 (no change)
- raise dependency on phpunit/phpunit 12.4.4
- raise dependency on phpunit/php-code-coverage 12.5.0
- raise dependency on sebastian/cli-parser 4.2

* Tue Sep  2 2025 Remi Collet <remi@remirepo.net> - 11.0.2-1
- update to 11.0.2 (no change)
- raise dependency on phpunit/phpunit 12.3.7
- raise dependency on phpunit/php-code-coverage 12.3.6

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 11.0.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Wed Jun 18 2025 Remi Collet <remi@remirepo.net> - 11.0.1-1
- update to 11.0.1 (no change)
- raise dependency on phpunit/phpunit 12.1.6
- raise dependency on phpunit/php-code-coverage 12.3

* Fri Feb  7 2025 Remi Collet <remi@remirepo.net> - 11.0.0-1
- update to 11.0.0
- raise dependency on phpunit/phpunit 12.0
- raise dependency on phpunit/php-code-coverage 12
- raise dependency on phpunit/php-file-iterator 6
- raise dependency on sebastian/cli-parser 4
- raise dependency on sebastian/diff 7
- raise dependency on sebastian/version 6

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 9.0.2-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 9.0.2-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 9.0.2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 9.0.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Sep 13 2023 Remi Collet <remi@remirepo.net> - 9.0.2-1
- update to 9.0.2
- raise dependency on phpunit/php-code-coverage 10.1.5

* Mon Sep 11 2023 Remi Collet <remi@remirepo.net> - 9.0.1-1
- update to 9.0.1

* Fri Sep  1 2023 Remi Collet <remi@remirepo.net> - 9.0.0-1
- update to 9.0.0
- raise dependency on PHP 8.1
- raise dependency on phpunit/phpunit 10
- raise dependency on phpunit/php-code-coverage 10
- raise dependency on phpunit/php-file-iterator 4
- raise dependency on sebastian/cli-parser 2
- raise dependency on sebastian/diff 5
- raise dependency on sebastian/version 4

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 8.2.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 8.2.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 8.2.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Mar 24 2022 Remi Collet <remi@remirepo.net> - 8.2.1-1
- update to 8.2.1

* Tue Mar 22 2022 Remi Collet <remi@remirepo.net> - 8.2.0-5
- fix for phpunit/php-code-coverage 9.2.13
  from https://github.com/sebastianbergmann/phpcov/pull/116

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 8.2.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Tue Jul 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 8.2.0-3
- Second attempt - Rebuilt for
  https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri Jan 29 2021 Remi Collet <remi@remirepo.net> - 8.2.0-2
- fix test suite and FTBFS

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 8.2.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Fri Oct  2 2020 Remi Collet <remi@remirepo.net> - 8.2.0-1
- update to 8.2.0
- raise dependency on phpunit/php-code-coverage 9.2

* Wed Sep 23 2020 Remi Collet <remi@remirepo.net> - 8.1.2-1
- update to 8.1.2 (no change)
- raise dependency on phpunit/php-code-coverage 9.1.11

* Fri Sep 11 2020 Remi Collet <remi@remirepo.net> - 8.1.1-1
- update to 8.1.1 (no change)

* Thu Aug 13 2020 Remi Collet <remi@remirepo.net> - 8.1.0-1
- update to 8.1.0
- sources from git snapshot
- add dependency on phpunit/php-file-iterator
- add dependency on sebastian/cli-parser
- drop depency on sebastian/finder-facade
- drop dependency on Symfony
- raise dependency on phpunit/phpunit 9.3
- raise dependency on phpunit/php-code-coverage 9.1

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 7.0.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Thu Mar  5 2020 Remi Collet <remi@remirepo.net> - 7.0.2-1
- update to 7.0.2
- raise dependency on PHP 7.3
- raise dependency on phpunit/phpunit 9
- raise dependency on phpunit/php-code-coverage 8
- raise dependency on sebastian/diff 4
- raise dependency on sebastian/finder-facade 2
- raise dependency on sebastian/version 3
- allow Symfony 5

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 6.0.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Mon Nov 18 2019 Remi Collet <remi@remirepo.net> - 6.0.1-1
- update to 6.0.1 (no change)

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 6.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Wed Feb 20 2019 Remi Collet <remi@remirepo.net> - 6.0.0-1
- update to 6.0.0
- raise dependency on PHP 7.2
- raise dependency on phpunit/php-code-coverage 7
- switch from phpunit7 to phpunit8
- ensure XDebug is enabled to run the test suite

* Sat Feb 02 2019 Fedora Release Engineering <releng@fedoraproject.org> - 5.0.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 5.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Tue Feb  6 2018 Remi Collet <remi@remirepo.net> - 5.0.0-1
- Update to 5.0.0
- raise dependency on PHP 7.1
- only for phpunit7
- raise dependency on phpunit/php-code-coverage 6
- raise dependency on sebastian/diff 3

* Fri Feb  2 2018 Remi Collet <remi@remirepo.net> - 4.0.5-1
- Update to 4.0.5
- allow phpunit7
- use package names on EL and Fedora < 27

* Thu Jan 18 2018 Remi Collet <remi@remirepo.net> - 4.0.4-1
- Update to 4.0.4 (no change)
- raise dependency on symfony/console 3
- use range dependency on F27

* Sun Nov 19 2017 Remi Collet <remi@remirepo.net> - 4.0.3-1
- Update to 4.0.3
- Allow Symfony 4

* Sun Oct 22 2017 Remi Collet <remi@remirepo.net> - 4.0.2-1
- Update to 4.0.2
- raise dependency on phpunit/php-code-coverage 5.2.1
- drop dependency on php-phpunit-diff
- add dependency on php-sebastian-diff2

* Thu Jul 27 2017 Fedora Release Engineering <releng@fedoraproject.org> - 4.0.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Fri Apr 28 2017 Remi Collet <remi@remirepo.net> - 4.0.1-1
- Update to 4.0.1

* Mon Apr 24 2017 Remi Collet <remi@remirepo.net> - 4.0.0-2
- fix composer provide (from review #1420384)
- fix composer.json perm

* Wed Feb  8 2017 Remi Collet <remi@fedoraproject.org> - 4.0.0-1
- rename to phpcov
- update to 4.0.0
- change dependencies to PHPUnit v6

* Fri Jun  3 2016 Remi Collet <remi@fedoraproject.org> - 3.1.0-1
- Update to 3.1.0
- raise dependency on phpunit/php-code-coverage >= 4.0
- drop the autoloader template, simply generate it

* Mon Apr 18 2016 Remi Collet <remi@fedoraproject.org> - 3.0.0-3
- allow sebastian/version 2.0

* Sat Jan  9 2016 Remi Collet <remi@fedoraproject.org> - 3.0.0-1
- update to 3.0.0
- raise minimal PHP version to 5.6
- raise dependencies on phpunit ~5.0, php-code-coverage ~3.0
- allow symfony 3
- run test suite with both PHP 6 and 7 when available

* Mon Oct  5 2015 Remi Collet <remi@fedoraproject.org> - 2.0.2-1
- update to 2.0.2
- allow PHPUnit 5

* Wed Jun 25 2014 Remi Collet <remi@fedoraproject.org> - 2.0.1-1
- update to 2.0.1
- composer dependencies

* Wed Apr 30 2014 Remi Collet <remi@fedoraproject.org> - 2.0.0-1
- update to 2.0.0
- sources from github

* Thu Sep 12 2013 Remi Collet <remi@fedoraproject.org> - 1.1.0-1
- initial package
