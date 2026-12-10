%bcond tests 1
# The azure-key-vault extra needs python-azure-keyvault-secrets>=4.8.0, but
# azure-cli is not ready:
# https://src.fedoraproject.org/rpms/python-azure-keyvault-secrets/pull-request/1
%bcond azure_key_vault 0
%bcond aws_secrets_manager 1
%bcond aws_systems_manager 1
# The gcp-secret-manager extra needs google-cloud-secret-manager>=2.23.1, but
# python-google-cloud-secret-manager is not packaged.
%bcond gcp_secret_manager 0

%global forgeurl https://github.com/pydantic/pydantic-settings
%global tag v%{version}

Name:           python-pydantic-settings
Version:        2.16.4
%forgemeta
Release:        %autorelease
Summary:        Settings management using pydantic

License:        MIT
URL:            %{forgeurl}
Source:         %{forgesource}

BuildArch:      noarch

BuildRequires:  tomcli
%if %{with tests}
# See dependency-groups.testing in pyproject.toml.
# We list test dependencies manually to avoid having to patch out verious
# unwanted and unnecessary dependencies:
#
# - coverage (coverage analysis)
# - pytest-examples, moto: not packaged, not mandatory
# - pytest-pretty: purely cosmetic
BuildRequires:  %{py3_dist pytest}
BuildRequires:  %{py3_dist pytest-mock}
%endif

%global _description %{expand:
Settings management using pydantic.}

%description %_description


%package -n python3-pydantic-settings
Summary:        %{summary}

%description -n python3-pydantic-settings %_description


%prep
%autosetup -p1 %{forgesetupargs}

# Erroring on warnings is too strict for downstream packaging
tomcli set pyproject.toml lists delitem \
    'tool.pytest.ini_options.filterwarnings' 'error'


%generate_buildrequires
%{pyproject_buildrequires %{shrink:
    --extras yaml
    --extras toml
    %{?with_azure_key_vault:--extras azure-key-vault}
    %{?with_aws_secrets_manager:--extras aws-secrets-manager}
    %{?with_aws_systems_manager:--extras aws-systems-manager}
    %{?with_gcp_secret_manager:--extras gcp-secret-manager}}}


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files --assert-license pydantic_settings


%check
%pyproject_verify_license
%if %{with tests}
# These would require python-pytest-examples, not packaged
ignore="${ignore-} --ignore=tests/test_docs.py"

# This works in a git checkout, but fails in the mock build environment
# (nothing is read from the FIFO). Why?
k="${k-}${k+ and }not test_read_dotenv_vars_from_fifo"
# Similarly, this works in a git checkout only:
# >       assert obj.toml_file_path == tmp_path / 'foo' / 'pyproject.toml'
# E       AssertionError: assert PosixPath('/builddir/build/BUILD/
#           python-pydantic-settings-2.16.4-build/pydantic-settings-2.16.4/
#           pyproject.toml') == ((PosixPath('/builddir/build/BUILD/
#           python-pydantic-settings-2.16.4-build/pydantic-settings-2.16.4/
#           pytest-tmp/test___init___no_file_99_0') / 'foo') /
#           'pyproject.toml')
# E        +  where PosixPath('/builddir/build/BUILD/
#               python-pydantic-settings-2.16.4-build/pydantic-settings-2.16.4/
#               pyproject.toml') = PyprojectTomlConfigSettingsSource(
#               toml_file=/builddir/build/BUILD/
#               python-pydantic-settings-2.16.4-build/pydantic-settings-2.16.4/
#               pyproject.toml,
#               toml_table_header=('tool', 'pydantic-settings')).toml_file_path
k="${k-}${k+ and }not (TestPyprojectTomlConfigSettingsSource and test___init___no_file[99])"

# Some tests create such long paths that mock may have a hard time cleaning
# them up from outside the chroot.
trap 'rm --recursive pytest-tmp' EXIT INT TERM

# Normally we would test solely against the installed package in the buildroot,
# but TestTraversableSupport only works if importlib.resources can recognize
# “tests” as a package. Thus we set PYTHONPATH:
PYTHONPATH="${PWD}" %pytest ${ignore-} -k "${k-}" -rs --verbose \
    --basetemp="${PWD}/pytest-tmp"
%endif


%files -n python3-pydantic-settings -f %{pyproject_files}
%doc README.md


%pyproject_extras_subpkg -n python3-pydantic-settings yaml toml
%if %{with azure_key_vault}
%pyproject_extras_subpkg -n python3-pydantic-settings azure-key-vault
%endif
%if %{with aws_secrets_manager}
%pyproject_extras_subpkg -n python3-pydantic-settings aws-secrets-manager
%endif
%if %{with aws_systems_manager}
%pyproject_extras_subpkg -n python3-pydantic-settings aws-systems-manager
%endif
%if %{with gcp_secret_manager}
%pyproject_extras_subpkg -n python3-pydantic-settings gcp-secret-manager
%endif


%changelog
%autochangelog
