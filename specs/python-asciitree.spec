%global pypi_name asciitree

Name:       python-%{pypi_name}
Version:    1.0.0
Release:    %autorelease
Summary:    Draws ASCII trees

License:    MIT
URL:        https://github.com/mbr/asciitree
Source:     %pypi_source

BuildArch:  noarch

%description
Sometimes you just want to draw ascii trees in your terminal.

Read the documentation at https://asciitree.readthedocs.io/en/stable/

%package -n python3-%{pypi_name}
Summary:        %{summary}

BuildRequires:  python3-devel
BuildRequires:  python3dist(pytest)

%description -n python3-%{pypi_name}
Sometimes you just want to draw ascii trees in your terminal.

Read the documentation at https://asciitree.readthedocs.io/en/stable/

%prep
%autosetup -n %{pypi_name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l %{pypi_name}

%check
%{pytest}

%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
