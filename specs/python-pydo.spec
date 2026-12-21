%global srcname pydo

Name: python-%{srcname}
Summary: PyDo - DigitalOcean python library
Version: 0.49.0
Release: 1%{?dist}

License: ASL 2.0

Url:            https://github.com/digitalocean/pydo
Source:         %{url}/archive/v%{version}/pydo-%{version}.tar.gz

BuildArch: noarch
BuildRequires: python3-devel
BuildRequires: python3dist(poetry-core)
# Test dependencies
BuildRequires:  python3dist(aioresponses)
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-asyncio)
BuildRequires:  python3dist(responses)

%global _description %{expand:
Official DigitalOcean Python Client based on the DO OpenAPIv3 specification.}
%description %_description

%package -n python3-pydo
Summary: %{summary}
%description -n python3-pydo %_description


%prep
%autosetup -n %{srcname}-%{version}


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files %{srcname}


%check
%pyproject_check_import
# Upstream test calls asyncio.get_event_loop() with no running loop, which
# raises RuntimeError on Python 3.14+. Drop the deselect once fixed upstream.
%pytest -rA --tb=short tests/mocked/. \
    --deselect tests/mocked/test_insights_prom_form.py::test_async_post_prom_query_awaits_pipeline


%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.md
%license LICENSE


%changelog
* Sun Dec 20 2026 Alex Manson <alex.manson@aiven.io> - 0.49.0-1
- Update to 0.49.0

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.33.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 0.33.0-4
- Rebuilt for Python 3.15

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.13.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild


* Wed Jul 30 2025 Alex Manson <dev@neurowinter.com>
- Inital release of 0.13.0
