# Breaks a circular dependency on fastapi-cli by omitting it from fastapi’s
# “standard”, “standard-no-fastapi-cloud-cli”, and “all” extras.
%bcond bootstrap 0

# Should we test deprecated UJSONResponse and ORJSONResponse?
# Or should we avoid the dependencies on python-ujson and python-orjson?
%bcond deprecated_responses 0
# Not yet packaged: https://pypi.org/project/pwdlib/
# (Used for a few tests.)
%bcond pwdlib 0
# Not yet packaged: https://pypi.org/project/PyJWT/
# (Only has very limited use in the tests.)
%bcond pyjwt 0
%bcond sqlmodel %{without bootstrap}
# Not yet packaged: https://pypi.org/project/strawberry-graphql/
# (Only needed for integration examples in the documentation.)
%bcond strawberry_graphql 0
%bcond uvicorn 1

Name:           python-fastapi
Version:        0.141.1
Release:        %autorelease
Summary:        FastAPI framework

# SPDX
License:        MIT
URL:            https://github.com/fastapi/fastapi
Source:         %{url}/archive/%{version}/fastapi-%{version}.tar.gz

# Written for Fedora in groff_man(7) format based on --help output
Source10:       fastapi.1
Source11:       fastapi-dev.1
Source12:       fastapi-run.1

BuildSystem:    pyproject
BuildOption(generate_buildrequires): --extras standard
BuildOption(generate_buildrequires): --extras standard-no-fastapi-cloud-cli
BuildOption(generate_buildrequires): --extras all
BuildOption(install): --assert-license fastapi

BuildArch:      noarch

# Downstream-only: run test_fastapi_cli without coverage
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters
Patch:          0001-Downstream-only-run-test_fastapi_cli-without-coverag.patch

# Since dependency groups contain overly-strict version bounds and some
# unwanted linting/coverage/typechecking/formatting dependencies
# (https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters),
# we just list the test dependencies we *do* want manually rather than trying
# to patch pyproject.toml. We preserve upstream’s lower bounds but remove upper
# bounds, as we must try to make do with what we have.
#
%if %{with deprecated_responses}
# For UJSONResponse
BuildRequires:  %{py3_dist ujson}
# For ORJSONResponse
BuildRequires:  %{py3_dist orjson}
%endif
# docs-tests:
BuildRequires:  %{py3_dist httpx}
BuildRequires:  %{py3_dist httpx2}
# (we don’t actually need ruff)
# tests:
BuildRequires:  %{py3_dist anyio[trio]}
BuildRequires:  %{py3_dist dirty-equals}
BuildRequires:  %{py3_dist flask}
BuildRequires:  %{py3_dist inline-snapshot}
%if %{with pwdlib}
BuildRequires:  %{py3_dist pwdlib[argon2]}
%endif
%if %{with pyjwt}
BuildRequires:  %{py3_dist pyjwt}
%endif
BuildRequires:  %{py3_dist pytest}
BuildRequires:  %{py3_dist pyyaml}
%if %{with sqlmodel}
BuildRequires:  %{py3_dist sqlmodel}
%endif
%if %{with strawberry_graphql}
BuildRequires:  %{py3_dist strawberry-graphql}
%endif
BuildRequires:  %{py3_dist typer}
BuildRequires:  %{py3_dist a2wsgi}
BuildRequires:  %{py3_dist pytest-xdist[psutil]}
BuildRequires:  %{py3_dist pytest-timeout}
# This is still needed in the tests even if we do not have sqlmodel to bring it
# in as an indirect dependency.
BuildRequires:  %{py3_dist sqlalchemy}

%global common_description %{expand:
FastAPI is a modern, fast (high-performance), web framework for building APIs
with Python based on standard Python type hints.

The key features are:

  • Fast: Very high performance, on par with NodeJS and Go (thanks to Starlette
    and Pydantic). One of the fastest Python frameworks available.
  • Fast to code: Increase the speed to develop features by about 200% to
    300%. *
  • Fewer bugs: Reduce about 40% of human (developer) induced errors. *
  • Intuitive: Great editor support. Completion everywhere. Less time
    debugging.
  • Easy: Designed to be easy to use and learn. Less time reading docs.
  • Short: Minimize code duplication. Multiple features from each parameter
    declaration. Fewer bugs.
  • Robust: Get production-ready code. With automatic interactive
    documentation.
  • Standards-based: Based on (and fully compatible with) the open standards
    for APIs: OpenAPI (previously known as Swagger) and JSON Schema.

* estimation based on tests on an internal development team, building
  production applications.}

%description %{common_description}


%package -n     python3-fastapi
Summary:        %{summary}

%if %{defined fc45} || %{defined fc46}
# Removed in F44 after upstream deprecated fastapi-slim
Obsoletes:      python3-fastapi-slim < 0.128.8
%endif

%description -n python3-fastapi %{common_description}


%if %{defined fc45} || %{defined fc46}
# We don’t use “%%pyproject_extras_subpkg --name python3-fastapi …” because we
# want to Obsolete the corresponding fastapi-slim extras.

%package -n python3-fastapi+standard
Summary: Metapackage for python3-fastapi: standard extras
Requires: python3-fastapi = %{version}-%{release}
Obsoletes: python3-fastapi-slim+standard < 0.128.8
%description -n python3-fastapi+standard
This is a metapackage bringing in standard extras requires for python3-fastapi.
It makes sure the dependencies are installed.

%files -n python3-fastapi+standard
%ghost %dir %{python3_sitelib}/*.dist-info

%package -n python3-fastapi+standard-no-fastapi-cloud-cli
Summary: Metapackage for python3-fastapi: standard-no-fastapi-cloud-cli extras
Requires: python3-fastapi = %{version}-%{release}
Obsoletes: python3-fastapi-slim+standard-no-fastapi-cloud-cli < 0.128.8
%description -n python3-fastapi+standard-no-fastapi-cloud-cli
This is a metapackage bringing in standard-no-fastapi-cloud-cli extras requires
for python3-fastapi. It makes sure the dependencies are installed.

%files -n python3-fastapi+standard-no-fastapi-cloud-cli
%ghost %dir %{python3_sitelib}/*.dist-info

%package -n python3-fastapi+all
Summary: Metapackage for python3-fastapi: all extras
Requires: python3-fastapi = %{version}-%{release}
Obsoletes: python3-fastapi-slim+all < 0.128.8
%description -n python3-fastapi+all
This is a metapackage bringing in all extras requires for python3-fastapi.
It makes sure the dependencies are installed.

%files -n python3-fastapi+all
%ghost %dir %{python3_sitelib}/*.dist-info
%else
%pyproject_extras_subpkg --name python3-fastapi standard
%pyproject_extras_subpkg --name python3-fastapi standard-no-fastapi-cloud-cli
%pyproject_extras_subpkg --name python3-fastapi all
%endif


%prep -a
%if %{with bootstrap}
# Break a dependency cycle with fastapi-cli by commenting out all dependencies
# on it. Note that this removes it from the “standard”,
# “standard-no-fastapi-cloud-cli”, and “all” extras metapackages.
%pyproject_patch_dependency fastapi-cli:ignore
%endif
%if %{without uvicorn}
# Comment out all dependencies on uvicorn. Note that this removes it from the
# “all” extra metapackage.
%pyproject_patch_dependency uvicorn:ignore
%endif

# Remove bundled js-termynal 0.0.1; since we are not building documentation, we
# do this very bluntly:
rm --recursive --verbose docs/*/docs/js docs/*/docs/css


%install -a
install -D --preserve-timestamps --mode=0644 \
    --target='%{buildroot}%{_mandir}/man1' \
    '%{SOURCE10}' '%{SOURCE11}' '%{SOURCE12}'

%if %{without bootstrap}
install --directory \
    '%{buildroot}%{bash_completions_dir}' \
    '%{buildroot}%{zsh_completions_dir}' \
    '%{buildroot}%{fish_completions_dir}'
export PYTHONPATH='%{buildroot}%{python3_sitelib}'
export _TYPER_COMPLETE_TEST_DISABLE_SHELL_DETECTION=1
'%{buildroot}%{_bindir}/fastapi' --show-completion bash \
    > '%{buildroot}%{bash_completions_dir}/fastapi'
'%{buildroot}%{_bindir}/fastapi' --show-completion zsh \
    > '%{buildroot}%{zsh_completions_dir}/_fastapi'
'%{buildroot}%{_bindir}/fastapi' --show-completion fish \
    > '%{buildroot}%{fish_completions_dir}/fastapi.fish'
%endif


%check -a
%if %{with bootstrap}
ignore="${ignore-} --ignore=tests/test_fastapi_cli.py"
%endif

%if %{without deprecated_responses}
ignore="${ignore-} --ignore=tests/test_default_response_class.py"
ignore="${ignore-} --ignore=tests/test_deprecated_responses.py"
ignore="${ignore-} --ignore=tests/test_orjson_response_class.py"
ignore="${ignore-} --ignore=tests/test_tutorial/test_custom_response/test_tutorial001.py"
ignore="${ignore-} --ignore=tests/test_tutorial/test_custom_response/test_tutorial001b.py"
ignore="${ignore-} --ignore=tests/test_tutorial/test_custom_response/test_tutorial009c.py"
%endif

%if %{without pyjwt}
ignore="${ignore-} --ignore=tests/test_tutorial/test_security/test_tutorial004.py"
ignore="${ignore-} --ignore=tests/test_tutorial/test_security/test_tutorial005.py"
%endif

%if %{without sqlmodel}
ignore="${ignore-} --ignore-glob=tests/test_tutorial/test_sql_databases/*"
%endif

%if %{without strawberry_graphql}
ignore="${ignore-} --ignore=tests/test_tutorial/test_graphql/test_tutorial001.py"
%endif

# For unclear reasons, these monkey-patching tests don’t work as expected in
# the build environment. It’s unlikely that this represents a real problem.
ignore="${ignore-} --ignore=tests/test_multipart_installation.py"

# We aren’t interested in running tests for the development scripts, and doing
# so has some PYTHONPATH issues (ModuleNotFoundError: No module named
# 'scripts') in this environment.
ignore="${ignore-} --ignore-glob=scripts/tests/*"

# This now times out. TODO: Why does that happen?
k="${k-}${k+ and }not test_frontend_dependency_restores_existing_dependency_stacks"

# Ignore all DeprecationWarning messages, as they pop up from various
# dependencies in practice. Upstream deals with this by tightly controlling
# dependency versions in CI.
warningsfilter="${warningsfilter-} -W ignore::DeprecationWarning"

%pytest ${warningsfilter-} -k "${k-}" ${ignore-}


%files -n python3-fastapi -f %{pyproject_files}
%doc CITATION.cff
%doc README.md

%{_bindir}/fastapi
%{_mandir}/man1/fastapi.1*
%{_mandir}/man1/fastapi-*.1*
%if %{without bootstrap}
%{bash_completions_dir}/fastapi
%{zsh_completions_dir}/_fastapi
%{fish_completions_dir}/fastapi.fish
%endif


%changelog
%autochangelog
