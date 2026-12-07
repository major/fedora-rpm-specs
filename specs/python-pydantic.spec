%bcond tests 1
# Optional pydantic-core integration tests (no effect if tests are disabled)
%bcond numpy_tests 1
%bcond pandas_tests 1
%bcond inline_snapshot_tests 1

# Pydantic and pydantic-core are developed in the same upstream repository, and
# each Pydantic release depends on a precise patch release of pydantic-core, so
# it is simpler to build them from the same source package even though
# pydantic-core is versioned separately.
%global pydantic_version 2.14.4
%global pydantic_core_version 2.50.5
%global pydantic_release %{autorelease}
# Using the Pydantic version as a prefix ensures that pydantic-core’s release
# still increases monotonically even when a new Pydantic release has the same
# pydantic-core version as the previous release.
%global pydantic_core_release %{pydantic_version}^%{pydantic_release}
Name:           python-pydantic
Version:        %{pydantic_version}
Release:        %{pydantic_release}
Summary:        Data validation using Python type hinting

%global upstream_license MIT
# Licenses from Rust dependencies. See output of %%{cargo_license_summary}:
#
# (MIT OR Apache-2.0) AND Unicode-DFS-2016
# Apache-2.0 OR MIT
# BSD-2-Clause OR Apache-2.0 OR MIT
# MIT
# MIT OR Apache-2.0
# Unicode-3.0
# Unlicense OR MIT
# Zlib
#
# LICENSE.dependencies contains a full license breakdown
%global additional_rust_licenses %{shrink:
    Unicode-3.0
    AND Unicode-DFS-2016
    AND Zlib
    AND (Apache-2.0 OR MIT)
    AND (BSD-2-Clause OR Apache-2.0 OR MIT)
    AND (Unlicense OR MIT)
    }
License:        %{upstream_license}
URL:            https://github.com/pydantic/pydantic
Source:         %{url}/archive/v%{pydantic_version}/pydantic-%{pydantic_version}.tar.gz

# Fix flaky `test_exceptions_and_markers_report_python_references()` test
# https://github.com/pydantic/pydantic/commit/4daf8820cf999b6df217f0797bdcf9bef734898b
#
# Fixes:
#
# Test test_exceptions_and_markers_report_python_references may pass unexpectedly
# https://github.com/pydantic/pydantic/issues/14345
Patch:          %{url}/commit/4daf8820cf999b6df217f0797bdcf9bef734898b.patch

BuildRequires:  cargo-rpm-macros
BuildRequires:  tomcli

# We need this version’s fixes for subpackages with custom Version/Release
BuildRequires:  (pyproject-rpm-macros >= 1.24.1 if pyproject-rpm-macros)

%global _description %{expand:
%{summary}.}

%description
%{summary}.


%package -n     python3-pydantic
Summary:        %{summary}
Version:        %{pydantic_version}
Release:        %{pydantic_release}

BuildArch:      noarch

#https://docs.fedoraproject.org/en-US/packaging-guidelines/#_requiring_base_package
Requires:       python3-pydantic-core = %{pydantic_core_version}-%{pydantic_core_release}

Recommends:     python3-pydantic+email

%description -n python3-pydantic
%{summary}.


# Note that the timezone extra has no dependencies on our platform.
%{pyproject_extras_subpkg %{shrink:
    --noarch --name python3-pydantic --dist-name pydantic
    email timezone}}


%package -n python3-pydantic-core
Summary:        Core functionality for Pydantic validation and serialization
License:        %{upstream_license} AND %{additional_rust_licenses}
Version:        %{pydantic_core_version}
Release:        %{pydantic_core_release}

%description -n python3-pydantic-core
%{summary}.


%package        doc
Summary:        Documentation for Pydantic
Version:        %{pydantic_version}
Release:        %{pydantic_release}

BuildArch:      noarch

%description    doc
This package includes the documentation for Pydantic in Markdown format.


%prep
%autosetup -C -p1

# Verify that the spec’s pydantic-core version matches the package metadata
[ '%{pydantic_core_version}' = "$(
  tomcli get pydantic-core/Cargo.toml package.version
)" ]

# Regarding coverage analysis, linters, typecheckers, profilers, etc., see:
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters
#
# only used with devtools, which we lack
%pyproject_patch_dependency ansi2html:ignore
# coverage analysis
%pyproject_patch_dependency coverage:ignore
# not packaged, not mandatory
%pyproject_patch_dependency devtools:ignore
# only for benchmarking
%pyproject_patch_dependency faker:ignore
# profiler
%pyproject_patch_dependency memray:ignore
# only for benchmarking
%pyproject_patch_dependency pytest-benchmark:ignore
%pyproject_patch_dependency pytest-codspeed:ignore
# not packaged, not mandatory
%pyproject_patch_dependency pytest-examples:ignore
# profiler
%pyproject_patch_dependency pytest-memray:ignore
# purely cosmetic
%pyproject_patch_dependency pytest-pretty:ignore
# not packaged, not mandatory
%pyproject_patch_dependency pytest-run-parallel:ignore
# not needed for downstream tests
%pyproject_patch_dependency pytest-timeout:ignore
# “used in docs tests” that we do not run
%pyproject_patch_dependency sqlalchemy:ignore
# we rely on the system timezone database, not on PyPI tzdata
%pyproject_patch_dependency tzdata:ignore

# Handle conditional test dependencies.
%if %{without numpy_tests}
%pyproject_patch_dependency numpy:ignore
%endif
%if %{without pandas_tests}
%pyproject_patch_dependency pandas:ignore
%endif
%if %{without inline_snapshot_tests}
%pyproject_patch_dependency inline-snapshot:ignore
%endif

# All additional pytest options are currently for benchmarking or coverage.
tomcli-set pyproject.toml del tool.pytest.addopts
# Work around patched-out pytest-run-parallel plugin dependency (avoid
# "pytest.PytestUnknownMarkWarning: Unknown pytest.mark.thread_unsafe" error)
tomcli-set pyproject.toml append tool.pytest.markers \
    'thread_unsafe: mark as incompatible with patched-out pytest-run-parallel'

cd pydantic-core/

# All additional pytest options are currently for benchmarking or coverage.
tomcli-set pyproject.toml del tool.pytest.ini_options.addopts
# Work around patched-out pytest-run-parallel plugin dependency (avoid
# "pytest.PytestUnknownMarkWarning: Unknown pytest.mark.thread_unsafe" error)
tomcli-set pyproject.toml append tool.pytest.ini_options.markers \
    'thread_unsafe: mark as incompatible with patched-out pytest-run-parallel'
# pytest-timeout is not needed for downstream tests
tomcli-set pyproject.toml del tool.pytest.ini_options.timeout
# Include LICENSE.dependencies in the .dist-info metadata and mark it %%license
tomcli-set pyproject.toml append project.license-files LICENSE.dependencies

# Upstream tests with certain dependencies on x86_64 only (and only on certain
# Python interpreter versions) due to the limited availability of precompiled
# wheels on PyPI. We have no such limitations, except that python-pandas is not
# available on i686.
tomcli-set pyproject.toml lists replace dependency-groups.testing-extra \
    'pandas; .*' 'pandas; platform_machine != "i686"'
tomcli-set pyproject.toml lists replace dependency-groups.testing-extra \
    'pytest-examples; .*' 'pytest-examples'
tomcli-set pyproject.toml lists replace dependency-groups.testing-extra \
    'numpy; .*' 'numpy'

# Remove unused Cargo config that contains buildflags for Darwin
rm --verbose .cargo/config.toml

%cargo_prep


%generate_buildrequires
%{pyproject_buildrequires %{shrink:
    --extras email,timezone
    %{?with_tests:--dependency-groups dev,testing-extra}
    }}

cd pydantic-core/

%pyproject_buildrequires %{?with_tests:--dependency-groups dev,testing-extra}
%cargo_generate_buildrequires


%build
%pyproject_wheel

cd pydantic-core/

%pyproject_verify_license %{upstream_license}
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%pyproject_wheel

# Docs are in MarkDown, and could be added since mkdocs is now available in
# Fedora.


%install
%pyproject_install
%pyproject_save_files --assert-license --dist-name pydantic pydantic
%pyproject_save_files --assert-license --dist-name pydantic_core pydantic_core


%check
%{pyproject_check_import %{shrink:
    --exclude pydantic.mypy --exclude pydantic.v1.mypy
    --dist-name pydantic}}
%pyproject_check_import --dist-name pydantic_core
# Verify that LICENSE.dependencies was included with the .dist-info
di='%{python3_sitearch}/pydantic_core-%{pydantic_core_version}.dist-info'
[ -n "$(find "%{buildroot}${di}" -name LICENSE.dependencies)" ]

%if %{with tests}
# We don’t build docs or care about benchmarking
x="${x-} --ignore=tests/test_docs.py"
x="${x-} --ignore=tests/benchmarks"
x="${x-} --ignore=tests/pydantic_core/benchmarks"
# This would require python-pytest-examples, not packaged
x="${x-} --ignore=tests/pydantic_core/test_docstrings.py"
%if %{without inline_snapshot_tests}
x="${x-} --ignore=tests/pydantic_core/validators/test_allow_partial.py"
%endif
# Due to patching out the pytest-timeout dependency:
x="${x-} -W ignore::pytest.PytestUnknownMarkWarning"
%pytest ${x-} -rs tests/
%endif


%files -n python3-pydantic -f %{pyproject_files --dist-name pydantic}
%doc CITATION.cff
%doc HISTORY.md
%doc README.md


%files -n python3-pydantic-core -f %{pyproject_files --dist-name pydantic-core}
%doc pydantic-core/README.md


%files doc
%license LICENSE
%doc docs/*


%changelog
%autochangelog
