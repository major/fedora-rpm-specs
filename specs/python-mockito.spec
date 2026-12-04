%global pypi_name mockito

Summary:        Python spying framework inspired by Java's Mockito
Name:           python-mockito
Version:        2.0.0
Release:        %autorelease
License:        MIT
URL:            https://github.com/kaste/%{pypi_name}-python
Source0:        %{url}/archive/%{version}/%{pypi_name}-python-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(numpy)

%global _description %{expand:
This spying framework allows to easily create mocks with a very readable syntax.}

%description
%{_description}

%prep
%autosetup -n %{pypi_name}-python-%{version}

%generate_buildrequires
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_buildrequires

%build
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%{pyproject_wheel}

%check
%pyproject_check_import
%pytest

%install
%{pyproject_install}
%pyproject_save_files -l mockito

%package -n python3-mockito
Summary: %{summary}

%description -n python3-mockito
%{_description}

%files -n python3-mockito -f %{pyproject_files}
%doc AUTHORS
%doc CHANGES.txt
%doc README.rst

%changelog
%autochangelog
