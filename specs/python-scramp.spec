%global pypi_name scramp

Name:           python-%{pypi_name}
Version:        1.5.0
Release:        %autorelease
Summary:        Implementation of the SCRAM protocol

License:        MIT-0
URL:            https://codeberg.org/tlocke/scramp
Source0:        %{pypi_source %{pypi_name} %{version}}
BuildArch:      noarch

%description
Scramp is pure-Python implementation of the SCRAM authentication protocol.

%package -n     python3-%{pypi_name}
Summary:        %{summary}

BuildRequires:  python3-devel
# The dependencies needed for testing don’t get auto-generated.
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-mock)

%description -n python3-%{pypi_name}
Scramp is a pure-Python implementation of the SCRAM authentication protocol.

%prep
%autosetup -n %{pypi_name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files %{pypi_name}

%check
%pyproject_check_import
%pytest -v

%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md
%license LICENSE

%changelog
%autochangelog
