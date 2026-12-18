"""Optimiseur de planning JDR : recherche exhaustive avec élagage (branch & bound)."""

HOME_BONUS = 60  # pèse plus que les préférences, beaucoup moins que « placer la séance »
SLOTS = [f"{d}{s}" for d in range(7) for s in range(2)]  # "<jour 0-6><0=après-midi, 1=soir>"


def optimize(state: dict, node_limit: int = 250_000) -> dict:
    """Retourne {"asg": {"<id_campagne>:<n° séance>": "<créneau>"}, "nodes": int}.

    Disponibilité d'un joueur : 0 = indispo, 1 = possible, 2 = préféré.
    Score : on maximise d'abord le nombre de séances placées, puis les préférences
    (soirs, cases ★) et on pénalise deux séances le même jour pour un même joueur.
    Les séances « épinglées » (camp["pin"][k]) sont fixées d'office.
    Le créneau « habituel » d'une séance (camp["home"][k]) reçoit un gros bonus : la séance y
    retourne dès que tous ses joueurs sont de nouveau disponibles.
    """
    players = {p["id"]: p for p in state.get("players", [])}

    def val(pid, slot):
        return players.get(pid, {}).get("av", {}).get(slot, 0)

    items = []
    for camp in state.get("camps", []):
        if not camp.get("pl"):
            continue
        pins = camp.get("pin") or []
        homes = camp.get("home") or []
        for k in range(int(camp.get("n", 1))):
            pin = pins[k] if k < len(pins) and pins[k] else ""
            home = homes[k] if k < len(homes) and homes[k] else ""
            items.append({"id": f'{camp["id"]}:{k}', "camp": camp, "pin": pin, "home": home})

    busy: set = set()
    day_count: dict = {}
    asg: dict = {}
    last: dict = {}

    def place(item, slot):
        gain = 1000 + (2 if slot[1] == "1" else 0)
        if item["home"] and slot == item["home"]:
            gain += HOME_BONUS
        for p in item["camp"]["pl"]:
            busy.add((p, slot))
            if val(p, slot) == 2:
                gain += 2
            key = (p, slot[0])
            gain -= 3 * day_count.get(key, 0)
            day_count[key] = day_count.get(key, 0) + 1
        return gain

    def unplace(item, slot):
        for p in item["camp"]["pl"]:
            busy.discard((p, slot))
            day_count[(p, slot[0])] -= 1

    base = 0
    for it in items:
        if it["pin"]:
            base += place(it, it["pin"])
            asg[it["id"]] = it["pin"]

    free = [it for it in items if not it["pin"]]

    def n_options(it):
        return sum(all(val(p, s) > 0 for p in it["camp"]["pl"]) for s in SLOTS)

    free.sort(key=lambda it: (n_options(it), it["camp"]["id"], it["id"]))

    best = {"score": -10**9, "asg": dict(asg)}
    nodes = 0

    def rec(i, cur):
        nonlocal nodes
        nodes += 1
        if nodes > node_limit:
            return
        if cur + (len(free) - i) * (1000 + HOME_BONUS + 40) <= best["score"]:
            return
        if i == len(free):
            if cur > best["score"]:
                best["score"], best["asg"] = cur, dict(asg)
            return
        it = free[i]
        cid = it["camp"]["id"]
        for x, slot in enumerate(SLOTS):
            if x <= last.get(cid, -1):
                continue
            if not all(val(p, slot) > 0 and (p, slot) not in busy for p in it["camp"]["pl"]):
                continue
            gain = place(it, slot)
            asg[it["id"]] = slot
            prev = last.get(cid)
            last[cid] = x
            rec(i + 1, cur + gain)
            if prev is None:
                del last[cid]
            else:
                last[cid] = prev
            del asg[it["id"]]
            unplace(it, slot)
        rec(i + 1, cur)  # option : laisser cette séance non placée

    rec(0, base)
    return {"asg": best["asg"], "nodes": nodes}