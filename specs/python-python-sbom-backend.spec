Name:           python-python-sbom-backend
Version:        0.1.2
Release:        %autorelease
Summary:        Add an SBOM to wheels built with your existing Python build backend

# This is developed in the same upstream repository as python-python-sbom. We
# deliver it as its own source package because it is versioned and released
# independently. We choose the PyPI sdist over the the full GitHub archive
# because it contains only the sources we actually need. If we did switch back
# to the GitHub archive, it would look like this:
#
#   %%global forgeurl https://github.com/tox-dev/python-sbom
#   %%global tag python-sbom-backend%%2F%%{version}
#   %%global archive python-sbom-python-sbom-backend-%%{version}.tar.gz
#   # Apache-2.0-licensed schemata are in src/python_sbom/_validate/schemas/.
#   # See the top-level README.md and the spec file for python-python-sbom.
#   SourceLicense:  %%{license} AND Apache-2.0
#   Source:         %%{forgeurl}/archive/%%{tag}/%%{archive}

License:        MIT
URL:            https://pypi.org/project/python-sbom-backend
Source:         %{pypi_source python_sbom_backend}

BuildSystem:    pyproject
BuildOption(generate_buildrequires): --dependency-groups test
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
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters
%pyproject_patch_dependency pytest-cov:ignore


%check -a
%pyproject_verify_license
%pytest --verbose


%files -n python3-python-sbom-backend -f %{pyproject_files}
%doc README.md


%changelog
%autochangelog
