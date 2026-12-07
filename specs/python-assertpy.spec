Summary:       Simple assertion library for unit testing in Python with a fluent API
Name:          python-assertpy
Version:       2.36.1
Release:       %autorelease
License:       BSD-3-Clause
URL:           https://github.com/assertpy/assertpy
Source:        https://github.com/assertpy/assertpy/releases/download/v%{version}/assertpy-%{version}.tar.gz
BuildSystem:   pyproject
BuildOption(install): --assert-license assertpy
BuildArch:     noarch
BuildRequires: %{py3_dist pytest}
BuildRequires: python3-attrs
BuildRequires: python3-hypothesis
BuildRequires: python3-jsonpath-ng
BuildRequires: python3-pytest-cov
BuildRequires: python3-ruff
BuildRequires: python3-typing-extensions
%global _description %{expand:
Simple assertions library for unit testing in Python with a nice fluent API.}
%description %{_description}

%package -n     python3-assertpy
Summary:        %{summary}
%description -n python3-assertpy %{_description}

%check -a
export PYTHONPATH=$(pwd):%{buildroot}%{python3_sitelib}
# Two tests need an install of assertpy present
%pytest --ignore=tests/test_inline_record.py --ignore=tests/test_pytest_plugin.py --ignore=tests/test_absent_cells.py

%files -n python3-assertpy -f %{pyproject_files}
%doc ARCHITECTURE.md CONTRIBUTING.md README.md SECURITY.md
%changelog
%autochangelog
