%global         srcname     yfinance
Version:        1.8.0

Name:           python-%{srcname}
Release:        %autorelease
Summary:        Download market data from Yahoo! Finance API

License:        Apache-2.0
URL:            https://github.com/ranaroussi/%{srcname}
Source:         %pypi_source %{srcname}

BuildArch:      noarch
BuildRequires:  python3-devel

%global _description %{expand:
Ever since Yahoo! finance decommissioned their historical data API, many
programs that relied on it to stop working.

yfinance aims to solve this problem by offering a reliable, threaded,
and Pythonic way to download historical market data from Yahoo! finance.}

%description %{_description}


%package -n python3-%{srcname}
Summary:        %{summary}

%description -n python3-%{srcname} %{_description}


%prep
%autosetup -n %{srcname}-%{version}

# curl_cffi is not packaged in Fedora. It is optional at runtime and
# yfinance falls back to plain requests when it is unavailable.
%pyproject_patch_dependency curl_cffi:ignore

# Remove the python shebang from non-executable files.
find yfinance -name "*.py" -exec sed -i -e '1{\@^#!/usr/bin/env python@d}' {} +

%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files yfinance


%check
%pyproject_check_import


%files -n python3-%{srcname} -f %{pyproject_files}
%license LICENSE.txt
%doc README.md


%changelog
%autochangelog
