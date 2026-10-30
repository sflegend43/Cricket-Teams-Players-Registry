with open('app.css', 'r', encoding='utf-8') as f:
    content = f.read()

content_norm = content.replace('\r\n', '\n')

# 1. Replace .squad-mix-strip and .squad-mix-pill
old_strip = """.squad-mix-strip {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 5px;
    width: 100%;
}

.squad-mix-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 3px;
    height: 34px;
    padding: 0 2px;
    border-radius: 999px;
    background: #0f1712;
    border: 1px solid #1e2b22;
    font-size: 11px;
    font-weight: 500;
    color: #d6dfd9;
    white-space: nowrap;
    letter-spacing: -0.015em;
    min-width: 0;
}

.squad-mix-pill b {
    font-weight: 700;
    color: #b4ff2c;
    font-size: 12.5px;
}

.squad-mix-pill.warn {
    border-color: rgba(255, 184, 77, 0.5);
    color: #ffb84d;
    background: rgba(255, 184, 77, 0.08);
}

.squad-mix-pill.warn b {
    color: #ffb84d;
}"""

new_strip = """.squad-mix-wrap {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 13px 15px;
    border-radius: 16px;
    border: 1px solid #1e2b22;
    background: rgba(8, 13, 10, 0.85);
}

.squad-mix-wrap .lbl,
.squad-view-dialog .lbl {
    font-size: 11.5px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted, #98a89d);
    font-weight: 700;
}

.roles,
.squad-view-dialog .roles {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    width: 100%;
}

.ro,
.squad-view-dialog .ro {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    border-radius: 11px;
    background: var(--panel-2, #0f1712);
    border: 1px solid var(--line, #1e2b22);
    font-size: 13px;
    color: #f3f7f1;
    min-width: 0;
    transition: 0.15s;
}

.ro i,
.squad-view-dialog .ro i {
    width: 9px;
    height: 9px;
    border-radius: 3px;
    background: var(--c);
    flex: none;
}

.ro span,
.squad-view-dialog .ro span {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.ro b,
.squad-view-dialog .ro b {
    margin-left: auto;
    font-weight: 700;
}

.ro.warn,
.squad-view-dialog .ro.warn {
    border-color: rgba(255, 184, 77, 0.5);
    color: var(--amber, #ffb84d);
    background: rgba(255, 184, 77, 0.08);
}

.ro.warn b,
.squad-view-dialog .ro.warn b {
    color: #ffb84d;
}"""

if old_strip in content_norm:
    content_norm = content_norm.replace(old_strip, new_strip, 1)
    print("Replaced squad-mix-strip styles in app.css")
else:
    print("Warning: old_strip not found")

# 2. Update media query overrides
old_mq = """    .squad-mix-strip {
        gap: 4px;
    }
    .squad-mix-pill {
        height: 36px;
        font-size: 11px;
    }
    .squad-mix-pill b {
        font-size: 12px;
    }"""

new_mq = """    .squad-mix-wrap {
        padding: 12px 14px;
    }
    .roles {
        gap: 5px;
    }
    .ro {
        padding: 7px 9px;
        font-size: 12px;
    }"""

if old_mq in content_norm:
    content_norm = content_norm.replace(old_mq, new_mq, 1)
    print("Updated media query in app.css")
else:
    print("Notice: old_mq not found or already changed")

with open('app.css', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content_norm.replace('\n', '\r\n'))

print("app.css saved successfully!")
