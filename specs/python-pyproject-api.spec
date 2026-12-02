Name:           python-pyproject-api
Version:        1.12.6
Release:        %autorelease
Summary:        API to interact with the python pyproject.toml based projects

License:        MIT
URL:            https://pyproject-api.readthedocs.org
Source:         %{pypi_source pyproject_api}
BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros

%global _description %{expand:
API to interact with the python pyproject.toml based projects.}

%description %_description

%package -n     python3-pyproject-api
Summary:        %{summary}

%description -n python3-pyproject-api %_description

%prep
%autosetup -n pyproject_api-%{version}
# Remove unneeded testing deps
sed -i "/covdefaults/d;/pytest-cov/d" pyproject.toml
# Remove version constraints
sed -i 's/"setuptools>=.*"/"setuptools"/' pyproject.toml
sed -i 's/"pytest>=.*"/"pytest"/' pyproject.toml
sed -i 's/"pytest-mock>=.*"/"pytest-mock"/' pyproject.toml
# Drop the python-sbom build dependency and its hatch build hook,
# python-sbom is not packaged in Fedora and only generates an SBOM
sed -i '/python-sbom\[hatch\]/d' pyproject.toml
sed -i '/^build\.hooks\.python-sbom/d' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires -g test

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files pyproject_api

%check
# Skip test_setuptools_prepare_metadata_for_build_wheel
# see https://github.com/tox-dev/pyproject-api/issues/153
k="not test_setuptools_prepare_metadata_for_build_wheel"
# test_reused_process_non_serializable_exit depends on exact CPython exception
# handling for non-serializable SystemExit codes (a Path/bytes exit code). On
# Python 3.15.2 the reused backend stops writing the response file for such a
# request, which upstream pyproject-api has not yet adapted to.
k="$k and not test_reused_process_non_serializable_exit"
%pytest -k "$k"

%files -n python3-pyproject-api -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
