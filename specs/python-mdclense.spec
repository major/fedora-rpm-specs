Name:           python-mdclense
Version:        0.1.2
Release:        %autorelease
Summary:        A library for cleaning, stripping markdown and converting it to text

License:        MIT
URL:            https://github.com/boadzie/mdclense
Source:         %{pypi_source mdclense}

BuildSystem:    pyproject
# Automatically extracted from wheel
BuildOption(install):  mdclense

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  %{py3_dist pytest}


# Fill in the actual package description to submit package to Fedora
%global _description %{expand: 
A lightweight, efficient Python library for
converting Markdown to plain text. mdclense strips away all Markdown formatting
while preserving the original content, making it perfect for text analysis,
content extraction, and data processing pipelines.}

%description %_description

%package -n     python3-mdclense
Summary:        %{summary}

%description -n python3-mdclense %_description


%check -a
%pytest


%files -n python3-mdclense -f %{pyproject_files}
%license License
%doc README.md

%changelog
%autochangelog
