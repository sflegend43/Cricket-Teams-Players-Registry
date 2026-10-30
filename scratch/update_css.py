with open('app.css', 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = "/* ==========================================================================\n   VIEW FULL SQUADS MODAL\n   ========================================================================== */"
end_marker = "/* ==========================================================================\n   RESPONSIVE OVERFLOW SAFEGUARDS FOR SERIES PAGE"

if start_marker not in content:
    print("start_marker not found!")
    exit(1)

if end_marker not in content:
    print("end_marker not found!")
    exit(1)

idx1 = content.index(start_marker)
idx2 = content.index(end_marker)

new_styles = """/* ==========================================================================
   VIEW SQUADS MODAL (Two-Pane Split Dialog - Redesign)
   ========================================================================== */

.squad-view-dialog {
    position: relative;
    width: 100%;
    max-width: 1100px;
    height: min(660px, calc(100vh - 48px));
    min-height: 420px;
    display: grid;
    grid-template-columns: minmax(290px, 340px) minmax(0, 1fr);
    border-radius: 24px;
    overflow: hidden;
    background: linear-gradient(180deg, rgba(11, 17, 13, 0.98), rgba(7, 11, 8, 0.99));
    border: 1px solid var(--line-2, #2a3b30);
    box-shadow: 0 0 0 1px rgba(180, 255, 44, 0.05), 0 0 70px rgba(180, 255, 44, 0.08), 0 50px 90px -40px #000;
    padding: 0;
}

.squad-view-dialog .side {
    display: flex;
    flex-direction: column;
    gap: 18px;
    padding: 24px;
    border-right: 1px solid var(--line, #1e2b22);
    background: rgba(7, 11, 8, 0.6);
    overflow: hidden;
    min-height: 0;
}

.squad-view-dialog .st {
    align-self: flex-start;
    height: 30px;
    display: inline-flex;
    align-items: center;
    gap: 9px;
    padding: 5px 13px;
    border-radius: 999px;
    border: 1px solid var(--lime-line, rgba(180, 255, 44, 0.42));
    background: var(--lime-soft, rgba(180, 255, 44, 0.12));
    color: var(--lime, #b4ff2c);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.squad-view-dialog .st i {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: currentColor;
    box-shadow: 0 0 8px currentColor;
}

.squad-view-dialog h1 {
    margin: 0;
    font-size: 25px;
    line-height: 1.15;
    letter-spacing: -0.03em;
    font-weight: 800;
    color: #f3f7f1;
}

.squad-view-dialog h1 span.squad-sub {
    display: block;
    color: var(--lime, #b4ff2c);
}

.squad-view-dialog .meta {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: -6px;
}

.squad-view-dialog .tag {
    padding: 4px 11px;
    border-radius: 999px;
    border: 1px solid var(--line-2, #2a3b30);
    font-size: 12.5px;
    color: #cfd9d2;
}

.squad-view-dialog .lbl {
    font-size: 11.5px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted, #98a89d);
    font-weight: 700;
    margin-bottom: 8px;
}

.squad-view-dialog .roles {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
}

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
}

.squad-view-dialog .ro i {
    width: 9px;
    height: 9px;
    border-radius: 3px;
    background: var(--c);
    flex: none;
}

.squad-view-dialog .ro b {
    margin-left: auto;
    font-weight: 700;
}

.squad-view-dialog .ro.warn {
    border-color: rgba(255, 184, 77, 0.5);
    color: var(--amber, #ffb84d);
}

.squad-view-dialog .main {
    display: flex;
    flex-direction: column;
    min-width: 0;
    min-height: 0;
}

.squad-view-dialog .mh {
    height: 76px;
    display: flex;
    align-items: center;
    padding: 0 74px 0 24px;
    border-bottom: 1px solid var(--line, #1e2b22);
    flex: none;
    overflow-x: auto;
}

.squad-view-dialog .x {
    position: absolute;
    top: 17px;
    right: 18px;
    width: 42px;
    height: 42px;
    border-radius: 12px;
    border: 1px solid var(--line-2, #2a3b30);
    background: transparent;
    display: grid;
    place-items: center;
    cursor: pointer;
    transition: 0.2s;
    z-index: 2;
    color: var(--muted, #98a89d);
}

.squad-view-dialog .x:hover {
    border-color: var(--lime-line, rgba(180, 255, 44, 0.42));
    color: var(--lime, #b4ff2c);
}

.squad-view-dialog .x svg {
    width: 21px;
    height: 21px;
}

.squad-view-dialog .teams {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}

.squad-view-dialog .team {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 7px 16px 7px 7px;
    border-radius: 999px;
    border: 1px solid var(--line-2, #2a3b30);
    background: transparent;
    cursor: pointer;
    text-align: left;
    transition: 0.2s;
    min-width: 0;
    color: inherit;
}

.squad-view-dialog .team:hover {
    border-color: #3d5044;
}

.squad-view-dialog .team[aria-selected="true"],
.squad-view-dialog .team.active {
    border-color: var(--lime, #b4ff2c);
    background: rgba(180, 255, 44, 0.07);
    box-shadow: 0 0 22px rgba(180, 255, 44, 0.1);
}

.squad-view-dialog .fl {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    overflow: hidden;
    border: 2px solid var(--line-2, #2a3b30);
    flex: none;
    display: grid;
    place-items: center;
    background: #0b110d;
}

.squad-view-dialog .team[aria-selected="true"] .fl,
.squad-view-dialog .team.active .fl {
    border-color: var(--lime-line, rgba(180, 255, 44, 0.42));
}

.squad-view-dialog .fl img,
.squad-view-dialog .fl svg {
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.squad-view-dialog .team b {
    display: block;
    font-size: 14.5px;
    font-weight: 600;
    line-height: 1.25;
    color: #f3f7f1;
}

.squad-view-dialog .team .sub {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 2px;
    font-size: 12px;
    color: var(--muted, #98a89d);
}

.squad-view-dialog .sq {
    display: inline-flex;
    align-items: center;
    gap: 6px;
}

.squad-view-dialog .sq i {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #6a7a70;
}

.squad-view-dialog .sq[data-s="Finalized"] {
    color: var(--lime, #b4ff2c);
}
.squad-view-dialog .sq[data-s="Finalized"] i {
    background: var(--lime, #b4ff2c);
    box-shadow: 0 0 8px var(--lime, #b4ff2c);
}
.squad-view-dialog .sq[data-s="Submitted"] {
    color: #d4f58f;
}
.squad-view-dialog .sq[data-s="Submitted"] i {
    background: #a6e63a;
}
.squad-view-dialog .sq[data-s="Draft"] {
    color: var(--amber, #ffb84d);
}
.squad-view-dialog .sq[data-s="Draft"] i {
    background: var(--amber, #ffb84d);
}

.squad-view-dialog .scroll {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 20px 20px 24px 24px;
    scrollbar-width: thin;
    scrollbar-color: #2c4033 transparent;
}

.squad-view-dialog .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 255px), 1fr));
    gap: 12px;
}

.squad-view-dialog .c {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    padding: 12px 14px;
    border-radius: 16px;
    border: 1px solid var(--line, #1e2b22);
    background: linear-gradient(180deg, var(--panel, #0a100c), #080d0a);
    transition: border-color 0.2s, background 0.2s;
}

.squad-view-dialog .c:hover {
    border-color: var(--lime-line, rgba(180, 255, 44, 0.42));
}

.squad-view-dialog .c[data-r="Batsman"] {
    --g: rgba(111, 211, 255, 0.25);
    --bc: rgba(111, 211, 255, 0.5);
    --c: var(--sky, #6fd3ff);
}

.squad-view-dialog .c[data-r="Bowler"] {
    --g: rgba(255, 143, 163, 0.25);
    --bc: rgba(255, 143, 163, 0.5);
    --c: var(--rose, #ff8fa3);
}

.squad-view-dialog .c[data-r="AllRounder"] {
    --g: rgba(255, 184, 77, 0.25);
    --bc: rgba(255, 184, 77, 0.5);
    --c: var(--amber, #ffb84d);
}

.squad-view-dialog .c[data-r="WicketKeeper"] {
    --g: rgba(180, 255, 44, 0.25);
    --bc: var(--lime-line, rgba(180, 255, 44, 0.42));
    --c: var(--lime, #b4ff2c);
}

.squad-view-dialog .av {
    width: 62px;
    height: 62px;
    border-radius: 50%;
    overflow: hidden;
    flex: none;
    display: grid;
    place-items: end center;
    background: radial-gradient(circle at 50% 30%, var(--g), transparent 75%), #0b110d;
    border: 1.5px solid var(--bc);
}

.squad-view-dialog .av img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.squad-view-dialog .av svg {
    width: 56px;
    height: auto;
}

.squad-view-dialog .ci {
    min-width: 0;
    display: grid;
    gap: 3px;
}

.squad-view-dialog .ci b {
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: #f3f7f1;
}

.squad-view-dialog .rl {
    justify-self: start;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--c);
}

.squad-view-dialog .rl em {
    font-style: normal;
    color: var(--muted, #98a89d);
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: none;
    font-size: 12px;
}

.squad-view-dialog .ci small {
    font-size: 12.5px;
    color: var(--muted, #98a89d);
    line-height: 1.35;
}

.squad-view-dialog .empty {
    margin: 24px 0;
    padding: 56px 20px;
    text-align: center;
    border: 1px dashed var(--line-2, #2a3b30);
    border-radius: 18px;
    color: var(--muted, #98a89d);
    display: grid;
    gap: 6px;
    justify-content: center;
    justify-items: center;
}

.squad-view-dialog .empty b {
    color: var(--fg, #f3f7f1);
    font-size: 18px;
}

.squad-view-dialog .empty svg {
    width: 42px;
    height: 42px;
    color: #4d6154;
    margin-bottom: 6px;
}

@media (max-width: 820px) {
    .squad-view-dialog {
        grid-template-columns: 1fr;
        height: auto;
        overflow: visible;
        max-height: none;
    }
    .squad-view-dialog .side {
        border-right: 0;
        border-bottom: 1px solid var(--line, #1e2b22);
        padding: 20px 16px;
        padding-right: 64px;
        overflow: visible;
    }
    .squad-view-dialog .team {
        flex: 1 1 220px;
    }
    .squad-view-dialog .mh {
        height: auto;
        padding: 14px 64px 14px 16px;
    }
    .squad-view-dialog .scroll {
        overflow: visible;
        padding: 16px;
        max-height: 60vh;
    }
    .squad-view-dialog .x {
        top: 14px;
        right: 14px;
    }
}

"""

new_content = content[:idx1] + new_styles + content[idx2:]
with open('app.css', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Successfully updated app.css!")
