%bcond tests 1
%global forgeurl https://github.com/timvink/mkdocs-git-revision-date-localized-plugin

Name:           python-mkdocs-git-revision-date-localized-plugin
Version:        1.8.0
Release:        %autorelease
Summary:        Mkdocs plugin to display the last git modification date

License:        MIT
URL:            https://timvink.github.io/mkdocs-git-revision-date-localized-plugin/
Source:         %{forgeurl}/archive/v%{version}/mkdocs-git-revision-date-localized-plugin-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
%if 0%{?el10}
BuildRequires:  sed
%endif
%if %{with tests}
BuildRequires:  git-core
BuildRequires:  mkdocs-material
BuildRequires:  python3dist(mkdocs-gen-files)
BuildRequires:  python3dist(mkdocs-monorepo-plugin)
BuildRequires:  python3dist(mkdocs-static-i18n)
BuildRequires:  python3dist(pytest)
%endif

%global _description %{expand:
This package is a MkDocs plugin that enables displaying the date of the last
git modification of a page. The plugin uses babel and timeago.js to provide
different localized date formats. It was originally forked from
mkdocs-git-revision-date-plugin.}

%description %_description

%package -n     python3-mkdocs-git-revision-date-localized-plugin
Summary:        %{summary}
# no longer in 1.5.0
Obsoletes:      python3-mkdocs-git-revision-date-localized-plugin+all < 1.5.0
Obsoletes:      python3-mkdocs-git-revision-date-localized-plugin+base < 1.5.0

%description -n python3-mkdocs-git-revision-date-localized-plugin %_description

%prep
%autosetup -p1 -n mkdocs-git-revision-date-localized-plugin-%{version}
%if 0%{?el10}
sed -i 's:setuptools>=70.0:setuptools>=69.0:' pyproject.toml
%endif

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l mkdocs_git_revision_date_localized_plugin

%check
# /etc/localtime is empty in the buildroot, breaking babel
export TZ=UTC

%if %{with tests}
git config --global user.email mock-build@example.com
git config --global user.name 'Mock build'
# Disable tests that need to be run inside a git repository
%pytest -v \
  --deselect='tests/test_builds.py::test_tags_are_replaced[mkdocs file: basic_project/mkdocs_theme_timeago_locale.yml]' \
  --deselect='tests/test_builds.py::test_tags_are_replaced[mkdocs file: basic_project/mkdocs_theme_timeago.yml]' \
  --deselect='tests/test_builds.py::test_tags_are_replaced[mkdocs file: basic_project/mkdocs_theme_timeago_override.yml]' \
  --deselect='tests/test_builds.py::test_tags_are_replaced[mkdocs file: basic_project/mkdocs_theme_timeago_instant.yml]' \
  --deselect='tests/test_builds.py::test_tags_are_replaced[mkdocs file: basic_project/mkdocs_timeago_locale.yml]' \
  --deselect='tests/test_builds.py::test_tags_are_replaced[mkdocs file: basic_project/mkdocs_timeago.yml]' \
  --deselect='tests/test_builds.py::test_tags_are_replaced[mkdocs file: techdocs-core/mkdocs.yml]' \
  --deselect=tests/test_builds.py::test_build_material_theme \
  --deselect=tests/test_builds.py::test_material_theme_locale \
  --deselect=tests/test_builds.py::test_material_theme_no_locale \
  --deselect=tests/test_builds.py::test_exclude_pages \
  --deselect='tests/test_plugin.py::test_site_locale_from_fixtures[mkdocs.yml-en]' \
  --deselect='tests/test_plugin.py::test_site_locale_from_fixtures[mkdocs_plugin_locale.yml-nl]' \
  --deselect='tests/test_plugin.py::test_site_locale_from_fixtures[mkdocs_theme_language.yml-de]' \
  --deselect='tests/test_plugin.py::test_site_locale_from_fixtures[mkdocs_theme_no_locale.yml-en]' \
  --deselect='tests/test_plugin.py::test_site_locale_from_fixtures[mkdocs_theme_locale_and_language.yml-zh]' \
  --deselect='tests/test_plugin.py::test_site_locale_from_fixtures[mkdocs_theme_locale_and_language_5char.yml-pt-BR]' \
  %{nil}
%else
%pyproject_check_import
%endif

%files -n python3-mkdocs-git-revision-date-localized-plugin -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
