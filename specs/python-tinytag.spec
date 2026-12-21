Name:           python-tinytag
Version:        2.3.2
Release:        %autorelease
Summary:        Read audio file metadata

License:        MIT
URL:            https://github.com/tinytag/tinytag
Source:         %{pypi_source tinytag}

BuildSystem:    pyproject
BuildOption(install):  -l tinytag

BuildArch:      noarch
BuildRequires:  python3-devel


%global _description %{expand:
Python library for reading audio file metadata.}

%description %_description

%package -n     python3-tinytag
Summary:        %{summary}

%description -n python3-tinytag %_description


%files -n python3-tinytag -f %{pyproject_files}


%changelog
%autochangelog
