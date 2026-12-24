Name:           python-pydantic-graph
Version:        2.84.0
Release:        %autorelease
Summary:        Graph and state machine library

License:        MIT
# git https://github.com/pydantic/pydantic-ai/tree/main/pydantic_graph
URL:            https://pydantic.dev/docs/ai/graph/graph/
Source:         %{pypi_source pydantic_graph}

BuildSystem:    pyproject
BuildOption(install):  --assert-license pydantic_graph

BuildArch:      noarch
BuildRequires:  python3-devel


# Fill in the actual package description to submit package to Fedora
%global _description %{expand:
Graph and finite state machine library.

This library is developed as part of Pydantic AI, however it has no dependency
on pydantic-ai or related packages and can be considered as a pure graph-based
state machine library. You may find it useful whether or not you're using
Pydantic AI or even building with GenAI.

As with Pydantic AI, this library prioritizes type safety and use of common
Python syntax over esoteric, domain-specific use of Python syntax.

pydantic-graph allows you to define graphs using standard Python syntax. In
particular, edges are defined using the return type hint of nodes.}

%description %_description

%package -n     python3-pydantic-graph
Summary:        %{summary}

%description -n python3-pydantic-graph %_description


#no pytest as upstream tests uses pydantic modules that are not yet packaged

%files -n python3-pydantic-graph -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
