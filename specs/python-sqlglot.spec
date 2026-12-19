%global debug_package %{nil}

Name:           python-sqlglot
Version:        30.41.0
Release:        1%{?dist}
Summary:        SQL Parser and Transpiler
License:        MIT
URL:            https://github.com/tobymao/sqlglot
Source0:        https://github.com/tobymao/sqlglot/archive/refs/tags/v%{version}.tar.gz
BuildRequires:  python3-devel
# for tests
BuildRequires:  python3-pytest
BuildRequires:  python3-pytz
BuildRequires:  python3-dateutil
BuildRequires:  python-unversioned-command
Recommends:     python3-dateutil

%global _description %{expand:
SQLGlot is a no dependency Python SQL parser, transpiler, and optimizer.
It can be used to format SQL or translate between different dialects like
DuckDB, Presto, Spark, and BigQuery. It aims to read a wide variety of SQL
inputs and output syntactically correct SQL in the targeted dialects.

It is a very comprehensive generic SQL parser with a robust test suite. It
is also quite performant while being written purely in Python.

You can easily customize the parser, analyze queries, traverse expression
trees, and programmatically build SQL.

Syntax errors are highlighted and dialect incompatibilities can warn or
raise depending on configurations.}

%description %_description


%package -n python3-sqlglot
Summary: %{summary}

%description -n python3-sqlglot %{_description}

%prep
%autosetup -n sqlglot-%{version}

%generate_buildrequires
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_buildrequires

%build
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_wheel

%check
%ifarch %ix86
%global _extra -k 'not test_postgres and not test_bigquery_functions and not test_bigquery_functions and not test_to_int'
%else
%global _extra -k ""
%endif

# Two files needs python-duckdb which is too complex to build at the moment
%pytest --pyargs %{_extra} --ignore tests/test_optimizer.py --ignore tests/test_executor.py

%install
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_install
%pyproject_save_files sqlglot

%files -n python3-sqlglot -f %{pyproject_files}
%doc README.md

%changelog
* Fri Dec 18 2026 Terje Røsten <terjeros@gmail.com> - 30.41.0-1
- 30.41.0

* Fri Dec 11 2026 Terje Røsten <terjeros@gmail.com> - 30.40.0-1
- 30.40.0

* Sat Dec 05 2026 Terje Røsten <terjeros@gmail.com> - 30.38.0-1
- 30.38.0

* Thu Dec 03 2026 Terje Røsten <terjeros@gmail.com> - 30.37.0-1
- 30.37.0

* Thu Dec 03 2026 Terje Røsten <terjeros@gmail.com> - 30.36.0-2
- Fix Python 3.16 buils

* Wed Dec 02 2026 Terje Røsten <terjeros@gmail.com> - 30.36.0-1
- 30.36.0

* Tue Nov 17 2026 Terje Røsten <terjeros@gmail.com> - 30.31.0-1
- 30.31.0

* Sun Nov 08 2026 Terje Røsten <terjeros@gmail.com> - 30.30.0-1
- 30.30.0

* Mon Oct 19 2026 Terje Røsten <terjeros@gmail.com> - 30.23.0-1
- 30.23.0

* Wed Jul 22 2026 Python Maint <python-maint@redhat.com> - 5.2.0-17
- Rebuilt for Python 3.15.0b4 ABI change

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-16
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 03 2026 Python Maint <python-maint@redhat.com> - 5.2.0-15
- Rebuilt for Python 3.15

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-14
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 5.2.0-13
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 5.2.0-12
- Rebuilt for Python 3.14.0rc2 bytecode

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jun 02 2025 Python Maint <python-maint@redhat.com> - 5.2.0-10
- Rebuilt for Python 3.14

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Fri Jun 07 2024 Python Maint <python-maint@redhat.com> - 5.2.0-7
- Rebuilt for Python 3.13

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Mon Jan 22 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Jun 13 2023 Python Maint <python-maint@redhat.com> - 5.2.0-3
- Rebuilt for Python 3.12

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.2.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Sep 01 2022 Jonathan Wright <jonathan@almalinux.org> - 5.2.0-1
- Initial package build
- rhbz#2123519
