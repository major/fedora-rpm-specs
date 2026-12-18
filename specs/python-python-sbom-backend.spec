Name:           python-python-sbom-backend
Version:        0.1.1
Release:        %autorelease
Summary:        Add an SBOM to wheels built with your existing Python build backend

# This is developed in the same upstream repository as python-python-sbom. We
# deliver it as its own source package because it is versioned and released
# independently. We must use the full GitHub archive instead of the PyPI sdist
# because the latter lacks tests.
%global forgeurl https://github.com/tox-dev/python-sbom
%global tag python-sbom-backend%2F%{version}
%global archive python-sbom-python-sbom-backend-%{version}.tar.gz

License:        MIT
# Apache-2.0-licensed schemata are in src/python_sbom/_validate/schemas/.
# See the top-level README.md and the spec file for python-python-sbom.
SourceLicense:  %{license} AND Apache-2.0
URL:            https://pypi.org/project/python-sbom-backend
Source:         %{forgeurl}/archive/%{tag}/%{archive}

BuildSystem:    pyproject
BuildOption(generate_buildrequires): --directory python-sbom-backend
BuildOption(generate_buildrequires): --dependency-groups test
BuildOption(build): --directory python-sbom-backend
BuildOption(install): --assert-license python_sbom_backend

BuildArch:      noarch

%global common_description %{expand:
Add a PEP 770 software bill of materials (SBOM) to each wheel. Keep your
existing build requirements, add python-sbom-backend and select the matching
backend.}

%description %{common_description}


%package -n python3-python-sbom-backend
Summary:        %{summary}

%description -n python3-python-sbom-backend %{common_description}


%prep -a
# Show that nothing outside of python-sbom-backend/ is used in the build.
find . -mindepth 1 -maxdepth 1 ! -name python-sbom-backend \
    -execdir rm --recursive --verbose '{}' '+'

# We must work with what we have, and compatibility is quite good in practice.
%pyproject_patch_dependency uv_build:drop_upper

# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters
%pyproject_patch_dependency pytest-cov:ignore


%check -a
cd python-sbom-backend
%pyproject_verify_license
%pytest --verbose


%files -n python3-python-sbom-backend -f %{pyproject_files}
%doc python-sbom-backend/README.md


%changelog
%autochangelog
