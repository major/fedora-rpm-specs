%global pypi_name httpx_retries

Name:          python-httpx-retries
Version:       0.6.0
Release:       %autorelease
BuildArch:     noarch
Summary:       A retry layer for HTTPX
License:       MIT
URL:           https://github.com/will-ockmore/httpx-retries
VCS:           git:%{url}.git
Source:        %{pypi_source %pypi_name}
BuildRequires: python3-pytest
BuildRequires: python3-pytest-asyncio
BuildSystem:   pyproject
BuildOption(install): -l %{pypi_name}

%description
%{summary}.

%package -n python3-%{pypi_name}
Summary: %{summary}

%description -n python3-%{pypi_name}
%{summary}.

%check -a
%pytest

%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
