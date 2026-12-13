%global pypi_name eip712

Name:          python-%{pypi_name}
Version:       0.3.4
Release:       %autorelease
BuildArch:     noarch
Summary:       Message classes for typed structured data hashing and signing in Ethereum
License:       Apache-2.0
URL:           https://github.com/ApeWorX/eip712
VCS:           git:%{url}.git
Source:        %{pypi_source %pypi_name}
BuildRequires: python3-eth-account
BuildRequires: python3-eth-utils
BuildRequires: python3-hypothesis
BuildRequires: python3-pydantic
BuildRequires: python3-pytest
BuildRequires: python3-pytest-xdist
BuildSystem:   pyproject
BuildOption(install): -l %{pypi_name}

%description
%{summary}.

%package -n python3-%{pypi_name}
Summary: %{summary}

%description -n python3-%{pypi_name}
%{summary}.

%check -a
# Upstream's pytest addopts only enable coverage, and --no-cov is itself a
# pytest-cov option, so neither works without pytest-cov in the buildroot.
# Override addopts instead of pulling coverage tooling into the build.
#
# Deselect the 5000-example Hypothesis soak test. It is a randomised run that
# trips Hypothesis' time-based health checks on slower builders (seen on
# s390x), which says nothing about the package. Upstream likewise keeps it out
# of its main CI test job with the same expression.
%pytest -o addopts= -m "not fuzzing"

%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
