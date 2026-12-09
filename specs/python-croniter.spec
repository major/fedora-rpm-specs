# Created by pyp2rpm-3.2.3
%global pypi_name croniter

Name:           python-%{pypi_name}
Version:        7.0.0
Release:        %autorelease
Summary:        Iteration for datetime object with cron like format

License:        MIT
URL:            https://github.com/pallets-eco/croniter
Source0:        %{pypi_source}
BuildArch:      noarch

BuildRequires:  python3-pytz


%global _description %{expand:
croniter provides iteration for the datetime object with a cron like format.}

%description %_description


%package -n     python3-%{pypi_name}
Summary:        %{summary}
 
Requires:       python3-dateutil
%description -n python3-%{pypi_name} %_description


%prep
%autosetup -p1 -n %{pypi_name}-%{version}

# Relax packaging version requirement
%pyproject_patch_dependency hatchling:drop_constraints

%pyproject_patch_dependency packaging:ignore
%pyproject_patch_dependency pathspec:ignore
%pyproject_patch_dependency trove-classifiers:ignore


%generate_buildrequires
%pyproject_buildrequires -t

# Remove reundant script header to avoid rpmlint warnings
find -name \*.py -exec sed -i '/\/usr\/bin\/env python/{d;q}' {} +


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files -l %{pypi_name}


%check
%pyproject_verify_license
%pyproject_check_import croniter
# There is a tox but no tests
%tox


%files -n python3-%{pypi_name} -f %{pyproject_files}
%license LICENSE
%doc README.rst CHANGELOG.rst


%changelog
%autochangelog
