%bcond_without  tests
%bcond_without  docs

Summary:        Tool and Python library for interacting with Large Language Models
Name:           python-llm
Version:        0.38
Release:        1%{?dist}
License:        Apache-2.0
URL:            https://github.com/simonw/llm
Source:         https://github.com/simonw/llm/archive/%{version}/llm-%{version}.tar.gz
Patch:          0001-Relax-reqs.patch
Patch:          0002-Skip-tests-failing-with-sqlite-3.51.patch
BuildArch:      noarch
BuildConflicts: python3-pytest-vcr
BuildRequires:  python3-devel
%if %{with tests}
BuildRequires:  python3dist(llm-echo)
BuildRequires:  python3dist(numpy)
BuildRequires:  python3-httpx2-pytest
BuildRequires:  python3-pytest
BuildRequires:  python3-pytest-asyncio
BuildRequires:  python3-pytest-httpx
BuildRequires:  python3-pytest-recording
%endif
%if %{with docs}
BuildRequires:  make
BuildRequires:  python3-furo
BuildRequires:  python3-myst-parser
BuildRequires:  python3-sphinx-copybutton
BuildRequires:  python3-sphinx-markdown-builder
%endif
%global _description \
%{expand:
A CLI tool and Python library for interacting with Large Language Models,
both via remote APIs and with models that can be installed and run on
your own machine.
}
%description %_description

%package     -n python3-llm
Summary:        %{summary}
%description -n python3-llm %_description

%if %{with docs}
%package     -n python3-llm-docs
Summary:        Documentation of python3-llm
%description -n python3-llm-docs %_description
Package contains documentation of python-llm
%endif

%prep
%autosetup -p1 -n llm-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel
%if %{with docs}
(pushd docs && make man html)
rm -rf docs/_build/html/.buildinfo
find docs/_build/html -size 0 -delete
%endif

%install
%pyproject_install
%pyproject_save_files llm
%if %{with docs}
install -D -m0644 docs/_build/man/llm.1 %{buildroot}%{_mandir}/man1/llm.1
%endif

%check
%pyproject_verify_license
%pyproject_check_import
%if %{with tests}
export ISOLATED_CI_ENV=1
%pytest
%endif

%files -n python3-llm -f %{pyproject_files}
%doc README.*
%{_bindir}/llm
%if %{with docs}
%{_mandir}/man1/llm.1*
%endif

%if %{with docs}
%files -n python3-llm-docs
%doc docs/_build/html/
%endif

%changelog
* Wed Nov 18 2026 Terje Røsten <terjeros@gmail.com> - 0.38-1
- 0.38

* Sun Nov 15 2026 Terje Røsten <terjeros@gmail.com> - 0.37.2-1
- 0.37.2

* Thu Nov 05 2026 Terje Røsten <terjeros@gmail.com> - 0.37.1-1
- 0.37.1

* Mon Oct 12 2026 Terje Røsten <terjeros@gmail.com> - 0.36-1
- 0.36

* Thu Sep 03 2026 Terje Røsten <terjeros@gmail.com> - 0.34-1
- 0.34

* Mon Aug 24 2026 Terje Røsten <terjeros@gmail.com> - 0.33-2
- Add BuildConflicts

* Sat Aug 22 2026 Filipe Rosset <rosset.filipe@gmail.com> - 0.33-1
- Update to 0.33

* Sat Aug 22 2026 Filipe Rosset <rosset.filipe@gmail.com> - 0.32.1-1
- Update to 0.32.1

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.31-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 0.31-3
- Rebuilt for Python 3.15

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 0.31-2
- Bootstrap for Python 3.15

* Sat Apr 25 2026 Terje Røsten <terjeros@gmail.com> - 0.31-1
- 0.31

* Sun Apr 05 2026 Terje Røsten <terjeros@gmail.com> - 0.30-1
- 0.30

* Sun Apr 05 2026 Terje Røsten <terjeros@gmail.com> - 0.29-1
- 0.29

* Tue Feb 17 2026 Charalampos Stratakis <cstratak@redhat.com> - 0.28-3
- Fix compatibility with click 8.2+

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.28-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Dec 15 2025 Terje Røsten <terjeros@gmail.com> - 0.28-1
- 0.28

* Sat Nov 29 2025 Terje Røsten <terjeros@gmail.com> - 0.27.1-2
- Enable tests

* Mon Aug 25 2025 Terje Røsten <terjeros@gmail.com> - 0.27.1-1
- Initial package
