Name:           python-markdownify
Version:        1.2.4
Release:        %autorelease
Summary:        Convert HTML to markdown

License:        MIT
URL:            https://github.com/matthewwithanm/python-markdownify
# The PyPI sdist prunes the tests directory (see MANIFEST.in), so use the
# GitHub archive instead, which ships the upstream test suite.
Source:         %{url}/archive/refs/tags/%{version}/%{name}-%{version}.tar.gz

BuildSystem:    pyproject
BuildOption(install):  -l markdownify

BuildArch:      noarch
# tests
BuildRequires:  python3dist(pytest)


%global _description %{expand:
Convert HTML to markdown.}

%description %_description

%package -n     python3-markdownify
Summary:        %{summary}

%description -n python3-markdownify %_description

%install -a
sed -i '1s|^#!/usr/bin/env python|#!/usr/bin/python3|' %{buildroot}%{python3_sitelib}/markdownify/main.py
chmod 755 %{buildroot}%{python3_sitelib}/markdownify/main.py

%check -a
%pytest

%files -n python3-markdownify -f %{pyproject_files}
%{_bindir}/markdownify
%doc README.rst

%changelog
%autochangelog
