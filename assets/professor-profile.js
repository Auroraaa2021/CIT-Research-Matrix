// Shared professor profile drawer used by the Network Map (index.html) and the Research Explorer.
// Expects the drawer markup: #infoDrawer > #drawerTitle + #drawerList.
(function () {
    const DEPT_STYLE = {
        "CS":   { color: "#eaecf0", labelColor: "#333",    border: "#b0bec5", btnColor: "#546E7A" },
        "CE":   { color: "#d1e8d6", labelColor: "#137333", border: "#a5d6a7", btnColor: "#2e7d32" },
        "EE":   { color: "#795548", labelColor: "#fff",    border: "#5d4037", btnColor: "#5d4037" },
        "MATH": { color: "#ffcdd2", labelColor: "#b71c1c", border: "#ef9a9a", btnColor: "#c62828" }
    };
    const FALLBACK_STYLE = { color: '#eee', labelColor: '#333', border: '#ccc' };

    const LIST_SECTIONS = [
        ['TUM Focus Area', 'TUM FOCUS AREA'],
        ['EU Research Topics', 'EU RESEARCH TOPICS'],
        ['BMFTR Emerging', 'BMFTR EMERGING'],
        ['TUM Global Partners', 'TUM GLOBAL PARTNERS']
    ];

    function escapeHtml(s) {
        return String(s == null ? '' : s)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }

    function listSection(title, items) {
        if (!items || !items.length) return '';
        return `<div class="detail-section"><strong>${title}</strong><ul class="detail-list">` +
            items.map(i => `<li>${escapeHtml(i)}</li>`).join('') + `</ul></div>`;
    }

    // Excludes the CE copy of "Neuro-Engineering", matching the Network Map's existing rule.
    function visibleGroups(p) {
        return (p.research_group || []).filter(g => !(g.group_name === "Neuro-Engineering" && g.group_dept === "CE"));
    }

    function buildProfessorProfileHtml(p, opts = {}) {
        const deptStyle = opts.deptStyle || DEPT_STYLE;
        const collabSet = opts.collaborationInstitutes || new Set();
        let html = '';

        const dStyle = deptStyle[p.dept] || FALLBACK_STYLE;
        const badgeStyle = `background:${dStyle.color}; color:${dStyle.labelColor}; border:1px solid ${dStyle.border}; padding:2px 8px; border-radius:4px; font-weight:bold; font-size:12px;`;
        html += `<div class="detail-section"><strong>DEPARTMENT</strong><span style="${badgeStyle}">${escapeHtml(p.dept)}</span></div>`;

        const insts = p.inst || [];
        html += listSection('INSTITUTES', insts.filter(i => !collabSet.has(i)));
        html += listSection('COLLABORATIONS', insts.filter(i => collabSet.has(i)));

        const groups = visibleGroups(p);
        if (groups.length) {
            html += `<div class="detail-section"><strong>RESEARCH GROUPS</strong><ul class="detail-list">`;
            groups.forEach(g => {
                const gDs = deptStyle[g.group_dept] || { color: '#f0f0f0', labelColor: '#666', border: '#ddd' };
                const gBadgeStyle = `background:${gDs.color}; color:${gDs.labelColor}; border:1px solid ${gDs.border}; font-size:10px; padding:1px 5px; border-radius:3px; margin-left:6px; vertical-align:middle;`;
                html += `<li><span style="${gBadgeStyle}">${escapeHtml(g.group_dept)}</span> ${escapeHtml(g.group_name)}</li>`;
            });
            html += `</ul></div>`;
        }

        LIST_SECTIONS.forEach(([key, title]) => { html += listSection(title, p[key]); });

        if (opts.showResearchInterests) {
            html += listSection('RESEARCH KEYWORDS', p.research_keywords);
            html += listSection('POTENTIAL RESEARCH AREAS', p.potential_research_areas);
        }
        return html;
    }

    function titleHtml(p) {
        if (!p.website) return escapeHtml(p.name);
        return `<a href="${escapeHtml(p.website)}" target="_blank" rel="noopener" title="Open Link">${escapeHtml(p.name)}<span class="link-icon">↗</span></a>`;
    }

    function openProfessorProfile(p, opts = {}) {
        const drawer = document.getElementById('infoDrawer');
        if (!drawer || !p) return;
        document.getElementById('drawerTitle').innerHTML = titleHtml(p);
        document.getElementById('drawerList').innerHTML = buildProfessorProfileHtml(p, opts);
        drawer.classList.add('open');
    }

    function closeProfessorProfile() {
        const drawer = document.getElementById('infoDrawer');
        if (drawer) drawer.classList.remove('open');
    }

    window.CITProfile = {
        DEPT_STYLE, escapeHtml, visibleGroups,
        buildProfessorProfileHtml, openProfessorProfile, closeProfessorProfile
    };
})();
