Summary:        A simple database migration system for SQLite
Name:           python-sqlite-migrate
Version:        0.2
Release:        1%{?dist}
License:        Apache-2.0
URL:            https://pypi.python.org/project/sqlite-migrate/
Source:         https://github.com/simonw/sqlite-migrate/archive/refs/tags/%{version}.tar.gz
Patch:          python-sqlite-migrate-0.2-toml.patch
BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
%global _description \
A simple database migration system for SQLite, based on sqlite-utils

%description %{_description}

%package     -n python3-sqlite-migrate
Summary:        %{summary}
%description -n python3-sqlite-migrate %{_description}

%prep
%autosetup -p1 -n sqlite-migrate-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files sqlite_migrate

%check
%pyproject_verify_license
%pyproject_check_import
%pytest

%files -n python3-sqlite-migrate -f %{pyproject_files}
%license LICENSE
%doc README.md

%changelog
* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.1~b0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 03 2026 Python Maint <python-maint@redhat.com> - 0.1~b0-3
- Rebuilt for Python 3.15

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.1~b0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild
%autochangelog
