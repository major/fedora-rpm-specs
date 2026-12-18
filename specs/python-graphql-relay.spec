Name:           python-graphql-relay
Version:        3.2.0
Release:        %autorelease
Summary:        Relay library for graphql-core

License:        MIT
URL:            https://github.com/graphql-python/graphql-relay-py
Source:         %{pypi_source graphql-relay}

BuildSystem:    pyproject
BuildOption(install):  --assert-license graphql_relay

BuildArch:      noarch


%global _description %{expand:
GraphQL-relay-py is the Relay library for GraphQL-core.

It allows the easy creation of Relay-compliant servers using GraphQL-core.
}

%description %_description

%package -n     python3-graphql-relay
Summary:        %{summary}

%description -n python3-graphql-relay %_description

%prep -a
%pyproject_patch_dependency setuptools:drop_upper
%pyproject_patch_dependency poetry-core:drop_upper
%pyproject_patch_dependency graphql-core:drop_upper

%files -n python3-graphql-relay -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
