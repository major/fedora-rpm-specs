Name:           python-starlette
Version:        1.11.1
Release:        %autorelease
Summary:        The little ASGI library that shines

License:        BSD-3-Clause
URL:            https://starlette.dev
%global forgeurl https://github.com/encode/starlette
Source:         %{forgeurl}/archive/%{version}/starlette-%{version}.tar.gz

BuildSystem:    pyproject
BuildOption(generate_buildrequires): --extras full
BuildOption(install): --assert-license starlette

BuildArch:      noarch

BuildRequires:  tomcli

# The “dev” dependency group pins exact versions and contains many unwanted
# dependencies, e.g. linters and typecheckers (see
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters).
# It’s easier to maintain BuildRequires for testing manually.
BuildRequires:  %{py3_dist httpx2[zstd]}
BuildRequires:  %{py3_dist pytest}
BuildRequires:  %{py3_dist trio}
BuildRequires:  %{py3_dist typing_extensions}
# For blockbuster, see https://github.com/cbornet/blockbuster/issues/46 for why
# we would prefer not to package it.

%global common_description %{expand:
Starlette is a lightweight ASGI framework/toolkit, which is ideal for building
async web services in Python.

It is production-ready, and gives you the following:

  • A lightweight, low-complexity HTTP web framework.
  • WebSocket support.
  • In-process background tasks.
  • Startup and shutdown events.
  • Test client built on requests.
  • CORS, GZip, Static Files, Streaming responses.
  • Session and Cookie support.
  • 100%% test coverage.
  • 100%% type annotated codebase.
  • Few hard dependencies.
  • Compatible with asyncio and trio backends.
  • Great overall performance against independent benchmarks.}

%description %{common_description}


%package -n python3-starlette
Summary:        %{summary}

%description -n python3-starlette %{common_description}


%pyproject_extras_subpkg --name python3-starlette full


%prep -a
# Since uv-dynamic-versioning does not support an environment variable override
# similar to SETUPTOOLS_SCM_PRETEND_VERSION, the simplest thing we can do is to
# set the fallback-version in pyproject.toml. The alternative would be to add a
# BuildRequires on git-core, BuildOption(prep): -S git, and then make a git tag
# named v%%{version} in %%prep. The following is simpler and lighter-weight.
tomcli set pyproject.toml str tool.uv-dynamic-versioning.fallback-version \
    '%{version}'


%check -a
%pyproject_verify_license

# Requires python3dist(opentelemetry-sdk), formerly built from
# https://src.fedoraproject.org/rpms/python-opentelemetry, now retired and
# neither simple nor pleasant to bring back.
ignore="${ignore-} --ignore=tests/middleware/test_opentelemetry.py"

%pytest ${ignore-} --verbose


%files -n python3-starlette -f %{pyproject_files}
%doc README.md
%doc THREAT_MODEL.md


%changelog
%autochangelog
