Name:           python-mcp-types
Version:        2.4.0
Release:        %autorelease
Summary:        Model Context Protocol wire types

License:        MIT
URL:            https://github.com/modelcontextprotocol/python-sdk
Source:         %{pypi_source mcp_types}

BuildSystem:    pyproject
BuildOption(install):  -l mcp_types

BuildArch:      noarch


# Fill in the actual package description to submit package to Fedora
%global _description %{expand:
The wire types for the Model Context Protocol.}

%description %_description

%package -n     python3-mcp-types
Summary:        %{summary}

%description -n python3-mcp-types %_description


%files -n python3-mcp-types -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
