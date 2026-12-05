Name:           python-azure-mgmt-recoveryservicesbackup-passivestamp
Version:        1.0.0~b1
%global         pypi_version 1.0.0b1
Release:        %autorelease
Summary:        Azure Recoveryservicesbackup Passivestamp Library
License:        MIT
URL:            https://pypi.org/project/azure-mgmt-recoveryservicesbackup-passivestamp/
Source:         %{pypi_source azure_mgmt_recoveryservicesbackup_passivestamp %{pypi_version}}

BuildArch:      noarch

BuildRequires:  python3-devel

%global _description %{expand:
The Microsoft Azure Recoveryservicesbackup Passivestamp Management Client
Library}

%description %{_description}


%package -n python3-azure-mgmt-recoveryservicesbackup-passivestamp
Summary:        %{summary}

%description -n python3-azure-mgmt-recoveryservicesbackup-passivestamp %{_description}


%prep
%autosetup -n azure_mgmt_recoveryservicesbackup_passivestamp-%{pypi_version}


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files -l azure


# Like other Azure SDK packages, the tests expect Azure to be available
%check
%pyproject_check_import


%files -n python3-azure-mgmt-recoveryservicesbackup-passivestamp -f %{pyproject_files}
%doc README.md


%changelog
%autochangelog
