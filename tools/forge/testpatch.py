"""Puts the new hero and per-model stride into my own test copy of the game (never the shared one)."""
import re,shutil
G='/root/w/game_test/game/'; p=G+'view/hall_view.gd'; s=open('/mnt/project-files/hordehall-game/game/view/hall_view.gd').read(); old=open('/root/w/game_test_old/game/view/hall_view.gd').read()
if 'Keeper' not in s:
    a=s.index('\thero.hit = clampf('); b=s.index('Vector3(arm.x + 0.18, arm.y + 0.03, arm.z - 0.40 + recoil)))\n')+len('Vector3(arm.x + 0.18, arm.y + 0.03, arm.z - 0.40 + recoil)))\n')
    oa=old.index('\thero.visible = false\n\tgun.visible = false'); ob=old.index('clampf((sim.tx - sim.x) * 1.4, -1.0, 1.0))\n')+len('clampf((sim.tx - sim.x) * 1.4, -1.0, 1.0))\n')
    s=s[:a]+old[oa:ob]+s[b:]
    s=re.sub(r'(var hero\b[^\n]*\n)',r'\1var kp: Keeper\nvar _was := ""\nvar _kicked := 0.0\n',s,count=1)
    s=re.sub(r'\treturn Vector3\(sim\.x \+ 0\.78, 1\.30, -1\.55 \* gun_size\)','\treturn kp.muzzle() if kp and kp.gun else Vector3(sim.x + 0.78, 1.30, -1.55 * gun_size)',s)
    i=old.index('\tkp = Keeper.new()'); before=old[:i].rstrip('\n').split('\n')[-1]; blk=old[i:old.index('gun.scale = Vector3.ZERO\n')+len('gun.scale = Vector3.ZERO\n')]; print('anchor:',before); assert before+'\n' in s; s=s.replace(before+'\n',before+'\n'+blk,1)
s=s.replace('(STRIDE * tall)','(float(c.model.head.get("stride", STRIDE)) * tall)')
open(p,'w').write(s)
