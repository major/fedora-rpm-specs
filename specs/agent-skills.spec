# Spec for the Fedora AI/ML SIG Agent Skills Library.
# One subpackage per skill plus a metapackage that installs all of
# them. Context: https://forge.fedoraproject.org/ai-ml/skills-library/issues/3
#
# Skills install to the proposed system-level path:
#   /usr/share/agents/skills/<skill-name>/
#
# After installation, point your agent harness at the path, e.g.
# OpenCode: { "skills": { "paths": ["/usr/share/agents/skills"] } }

%global skillsdir %{_datadir}/agents/skills
%global skill_list fedora-compose-triage fedora-ftbfs-search fedora-packaging fedora-twif-wordpress-export meeting-secretary packit-pull-from-upstream-onboarding

Name:           agent-skills
Version:        0.2.0
Release:        %autorelease
Summary:        Metapackage installing all Fedora AI/ML SIG Agent Skills

License:        CC-BY-SA-4.0
URL:            https://forge.fedoraproject.org/ai-ml/skills-library
Source0:        %{url}/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch

# The main package is the metapackage: installing it pulls in every
# skill in the library. Each skill is also individually installable
# as "agent-skills-<skill-name>".
Requires:       agent-skills-fedora-compose-triage
Requires:       agent-skills-fedora-ftbfs-search
Requires:       agent-skills-fedora-packaging
Requires:       agent-skills-fedora-twif-wordpress-export
Requires:       agent-skills-meeting-secretary
Requires:       agent-skills-packit-pull-from-upstream-onboarding

%description
The Fedora AI/ML SIG maintains a library of Agent Skills:
self-contained, versioned directories of instructions and reference
material that give AI agents specialized knowledge for Fedora
community workflows.

This metapackage installs every skill in the library to the
system-level path /usr/share/agents/skills/, where each skill lands
in its own directory containing a SKILL.md entry point plus optional
references and assets.

After installation, point your agent harness at the skills path. For
example, in OpenCode:

    { "skills": { "paths": ["/usr/share/agents/skills"] } }


%package fedora-compose-triage
Summary:        Agent skill to triage Fedora compose-tracker issues
License:        CC-BY-SA-4.0

%description fedora-compose-triage
Staged workflow for investigating FINISHED_INCOMPLETE and DOOMED
composes by running one compose-tracker issue through a fixed
sequence of stages, each producing structured output for the next.


%package fedora-ftbfs-search
Summary:        Agent skill to search Bugzilla for Fedora FTBFS/FTI bugs
License:        CC-BY-SA-4.0

%description fedora-ftbfs-search
Search Bugzilla for existing Fails To Build From Source (FTBFS) or
Fails To Install (FTI) bugs for packages needing a rebuild.


%package fedora-packaging
Summary:        Agent skill for Fedora RPM packaging assistance
License:        CC-BY-SA-4.0

%description fedora-packaging
Fedora RPM packaging assistant. Helps create, update, modernize, and
review spec files using the official Fedora Packaging Guidelines.
Use when working on RPM spec files, Fedora dist-git workflows,
package reviews, or packaging questions.


%package fedora-twif-wordpress-export
Summary:        Agent skill to export This Week in Fedora to the Community Blog
License:        CC-BY-SA-4.0
Requires:       python3dist(markdown)
Requires:       python3dist(beautifulsoup4)

%description fedora-twif-wordpress-export
Export a This Week in Fedora edition from Fedora Forge to the Fedora
Community Blog as an unpublished Gutenberg post (draft or pending) for
human review. Publication and scheduling stay human actions in the
WordPress editor.


%package meeting-secretary
Summary:        Agent skill to turn Fedora Meetbot logs into Markdown posts
License:        CC-BY-SA-4.0

%description meeting-secretary
Transform Fedora Meetbot HTML log files into structured Markdown
outputs: Fedora Discussion summary posts and Forgejo ticket comments.


%package packit-pull-from-upstream-onboarding
Summary:        Agent skill to onboard packages to Packit pull-from-upstream
License:        CC-BY-SA-4.0

%description packit-pull-from-upstream-onboarding
Set up fully automated upstream-release tracking for a Fedora
dist-git package using Packit: new upstream releases are
automatically pulled into dist-git, the spec file is updated, and a
Koji build is triggered.


%prep
# Forgejo tag archives extract to a top-level "skills-library/".
%autosetup -n skills-library


%build
# Data-only package: nothing to compile.


%install
# RPM creates /usr/share/agents/ automatically because the dirs are
# listed as %%dir in every %%files section below.
install -m 0755 -vd %{buildroot}%{skillsdir}
for skill in %{skill_list}; do
    # cp -a preserves the executable bits on bundled asset scripts.
    cp -a "skills/${skill}" "%{buildroot}%{skillsdir}/${skill}"
done


%check
# Guard against packaging drift: every skill must ship a SKILL.md
# whose frontmatter "name" exactly matches its directory slug.
for skill in %{skill_list}; do
    test -f "%{buildroot}%{skillsdir}/${skill}/SKILL.md" \
        || { echo "ERROR: missing SKILL.md for ${skill}" >&2; exit 1; }
    grep -q "^name: ${skill}$" "%{buildroot}%{skillsdir}/${skill}/SKILL.md" \
        || { echo "ERROR: frontmatter name mismatch for ${skill}" >&2; exit 1; }
done


%files
%license LICENSE.txt
%doc README.md
%doc CONTRIBUTING.md


%files fedora-compose-triage
%license LICENSE.txt
%doc README.md CONTRIBUTING.md
%dir %{_datadir}/agents
%dir %{skillsdir}
%{skillsdir}/fedora-compose-triage/


%files fedora-ftbfs-search
%license LICENSE.txt
%doc README.md CONTRIBUTING.md
%dir %{_datadir}/agents
%dir %{skillsdir}
%{skillsdir}/fedora-ftbfs-search/


%files fedora-packaging
%license LICENSE.txt
%doc README.md CONTRIBUTING.md
%dir %{_datadir}/agents
%dir %{skillsdir}
%{skillsdir}/fedora-packaging/


%files fedora-twif-wordpress-export
%license LICENSE.txt
%doc README.md CONTRIBUTING.md
%dir %{_datadir}/agents
%dir %{skillsdir}
%{skillsdir}/fedora-twif-wordpress-export/


%files meeting-secretary
%license LICENSE.txt
%doc README.md CONTRIBUTING.md
%dir %{_datadir}/agents
%dir %{skillsdir}
%{skillsdir}/meeting-secretary/


%files packit-pull-from-upstream-onboarding
%license LICENSE.txt
%doc README.md CONTRIBUTING.md
%dir %{_datadir}/agents
%dir %{skillsdir}
%{skillsdir}/packit-pull-from-upstream-onboarding/


%changelog
%autochangelog
