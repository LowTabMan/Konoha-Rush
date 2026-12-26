"""Quiet contrapposto poses for the catalogue and editable Action library.
The world basis of each joint is converted to the very same local bone axes as the race.
"""
def pose_hands(no,s,sho,rot,upper,fore,hand,grip):
    # Pose targets are in the upright chest frame. Positive Y is the wearer's left.
    # An explicit palm plane keeps a hand seal readable in the catalogue.
    wrist=None
    pole=V((-.54,.81*s,-1.03))
    fingers=None
    def palm(direction,normal):
        z=-V(direction).normalized()
        y=z.cross(-V(normal)).normalized()
        x=y.cross(z)
        return mathutils.Matrix((x,y,z)).transposed()
    if no in (6,12,24,29):
        # Forearms cross in front of the armour. The right wrist rests higher.
        pad=.331 if no in (6,29,24) else .301
        wrist=(pad-.019,-s*.058,.295-s*.076)
        pole=V((.28,.94*s,-.87))
        fingers=palm((-.41,-s,.29),(-1,.03*s,-.1))
        grip=.48
    if no==28:
        wrist=(.289,.034*s,.269)
        pole=V((.61,s,-.87))
        fingers=palm((0,-.026*s,1),(0,-s,0))
        grip=0
    if (no in (1,9,10) and s<0) or (no in (17,23,25) and s>0):
        wrist=(.073,s*(sho+.003),.141)
        pole=V((-.51,1.31*s,.12))
        fingers=palm((.63,-s,-.51),(-1,-s,.21))
        grip=.859 if no not in (9,10,23) else .33
    if no==2 and s>0:
        wrist=(-.136,.449,.258)
        pole=V((-.64,.142,.27))
        fingers=palm((-.31,-.23,-1),(-1,0,0))
        grip=1.48
    if no==3:
        if s>0:
            wrist=(.243,.122,.476)
            fingers=palm((-.19,.279,1.),(.52,-1,-.28))
            grip=.68
        else:
            wrist=(.263,-.028,.393)
            fingers=palm((-.04,1,.34),(-1.,0,0))
            grip=.23
        pole=V((.42,.27*s,-.96))
    if no in (4,11) and s>0:
        wrist=(.276,.34,.461) if no==4 else (.276,.293,.471)
        fingers=palm((-.12,.38,1.),(-.78,-1.,.04))
        grip=.48
    if no==5 and s<0:
        wrist=(.275,-.043,.339)
        pole=V((-.15,-1.,-.51))
        fingers=palm((.09,1,-.71),(-.39,.55,-1))
        grip=.28
    if no==7 and s>0:
        wrist=(.277,.212,.445)
        fingers=palm((-.36,-.79,1),(-1.,-.32,.38))
        grip=.545
    if no in (13,14,15,18) and s<0:
        wrist=(.574,-.254,.408)
        pole=V((.05,-.621,-1.))
        if no==14:
            wrist=(.539,-.313,.356)
            pole=V((.097,-1.,-.76))
        if no==18:wrist=(.537,-.303,.568)
        if no==15:wrist=(.442,-.353,.197)
        fingers=palm((.13,-.171,1),(1,-.21,.36))
        grip=.084 if no!=15 else .37
    if no in (13,14,15) and s>0:
        wrist=(.229,.234,.172 if no!=15 else .344)
        fingers=palm((.18,-.909,.82 if no==15 else .17),(-.25,.78,.225 if no==15 else 1))
        grip=1.41 if no==13 else .19
    if no==16:
        wrist=(.079,.193*s,.061)
        pole=V((-.37,.44*s,0))
        fingers=palm((.02,-.31*s,-1),(-.42,-.8*s,0))
        grip=.39
    if no in (17,25) and s<0:
        wrist=(.438,-.362,.416)
        fingers=palm((1,.17,.412),(.3,.95,-.22))
        grip=1.86
    if no in (19,20,21,30) and s>0:
        wrist=(.331,.42,.481)
        if no==20:wrist=(.477,.403,.368)
        if no==21:wrist=(.437,.402,.36)
        if no==30:wrist=(.279,.472,.688)
        fingers=palm((.75,.427,.43 if no!=20 else .117),(-.13,-.32,1))
        if no in (21,30):fingers=palm((.64,-.25,-.72),(-1,-.1,-.6))
        grip=.177 if no in (19,20) else .665
    if no in (22,27) and s<0:
        wrist=(-.088,-.436,.536) if no==22 else (-.121,-.411,.446)
        pole=V((.24,-1.21,-.51))
        fingers=palm((-1.,-.12,.28),(.06,-.31,-1))
        grip=1.119
    if no in (4,8) and s<0:
        wrist=(.046,-sho-.079,.081) if no==4 else (.162,-.348,-.067)
        fingers=palm((-.36,.28,-1),(-.14,1,.25))
        grip=.53
    if no==23 and s<0:
        wrist=(.225,-.632,.339)
        fingers=palm((.761,.117,.17),(-.21,.88,-.1))
        grip=1.29
    if no==26:
        wrist=(.123,(sho+.194)*s,-.067)
        fingers=palm((.19,-.063*s,-1),(-.521,-s,-.04))
        grip=1.41
    if wrist is not None:
        arm,elbow=two_link(V((0,s*sho,.445)),V(wrist),.315,.29,pole,True)
        upper,fore,hand=rot@arm,rot@elbow,rot@fingers
    return upper,fore,hand,grip

def portrait_pose(h):
    no=h['no']
    sc,w=proportions(h)
    _,hip,sho=mounts(h)
    style=h['outfit']
    sign=-1 if no in (2,4,5,7,9,13,16,19,21,24,26,29) else 1
    broad=h['build']=='heavy'
    ready=no in (1,3,13,15,16,17,25,26,27)
    armor=style=='lamellar'
    width=.11 if broad else .085
    if ready:width+=.036
    if no in (3,10,19,5,18):width-=.041
    if no in (1,2,6,9,13,14,15,17,25,26,28,29,30):width+=.076
    fwd=(.103 if ready else .074)*sign
    tall=.955-.009*ready+.009*(no in (3,10,19,5,18))
    if no in (13,14,15):
        fwd=-.204
        tall-=.076
    if no in (1,6,9,17,25,26,28,29,30):tall-=.029
    root=V((0,-.024*sign,tall))
    pelvis=Rz(-.105*sign)@Rx(.028*sign)
    spine=Rz((.118 if not armor else .055)*sign)@Ry(-.046 if not ready else .039)@Rx(-.036*sign)
    head=Rz(-.169-.095*sign+.077*sin(no*4.1))@Ry(.028+.088*cos(no*.72))@Rx(-.041*sign)
    rot={'Path':mathutils.Matrix.Identity(3),'Pelvis':pelvis,'Spine':spine,'Neck':Rz(-.036)@Ry(.061),'Head':head}
    wind={3:.995,5:.858,6:.877,8:.55,9:.848,10:.966,11:.917,14:1.187,15:.944,16:.25,19:.76,20:.93,28:1.081}.get(no,.265)
    rot['Slipstream']=head@Ry(-wind)@Rz(.022)
    rot['Tailcoat']=spine@Ry(-(.295 if style in ('open','cloud') else .245))
    for k,s in (('.L',1),('.R',-1)):
        origin=root+pelvis@Y*(s*hip)
        target=V((s*fwd,(hip+width)*s,.09))
        thigh,calf=two_link(origin,target,.455,.455,V((1,.185*s,0)))
        rot['Thigh'+k]=thigh
        rot['Calf'+k]=calf
        rot['Sole'+k]=Rz(s*(.154-.076*s*sign))
        # Arm displacement is kept lateral at the waist for the rigid tassets and obi.
        spread=.211 if not broad else .32
        if style in ('cloud','open','lamellar','rope','sand','snake'):spread=.306
        if no in (16,26):spread=.329
        yaw=.206 if no not in (1,3,13,17,26) else .34
        lean=.134+.078*cos(no*2.39+s)
        bend=.276+.101*sin(no*2.03+s)
        if s==sign and ready:
            bend=.598
            lean=.24
        if no in (3,13,17,27) and s==-sign:
            bend=1.62
            lean=-.26
        upper=Rz(-s*yaw)@Ry(lean)@Rx(s*spread)
        fore=upper@Ry(-bend)@Rx(-s*(.244 if not broad else .285))
        hand=fore@Rz(-s*.81)@Ry(-.105)
        upper,fore,hand,grip=pose_hands(no,s,sho,spine,upper,fore,hand,.229 if not ready else .991)
        rot['Arm'+k]=upper
        rot['Fore'+k]=fore
        rot['Hand'+k]=hand
        rot['Fingers'+k]=hand@Ry(-grip)
        rot['Blink'+k]=head
        rot['Silk'+k]=head@Ry(-.711+s*.099)@Rz(.077)
    # The extra joint is a rigid mount at the pelvis while running. In the static
    # illustration pose its local transform moves the actual equipment into the hand.
    rot['Loadout']=pelvis
    mount=V((0,0,0))
    if no==9:
        # The scroll sits higher on the shoulder harness at rest.
        rot['Loadout']=Rz(-.084)
        mount=V((-.033,0,.145))
    if no==12:
        rot['Loadout']=Rx(-.158)
        mount=V((.022,.119,.237))
    if no in (4,8,19,20,22,23,27,30):
        side=-1 if no in (8,22,23,27) else 1
        key='.L' if side>0 else '.R'
        wrist=pelvis@Z*.14+spine@V((0,side*sho,.305))-rot['Arm'+key]@Z*.315-rot['Fore'+key]@Z*.29
        hand=rot['Hand'+key]
        grasp=wrist-hand@Z*.086-hand@X*.039
        if no==4:
            turn=spine@Rz(1.413)@Rx(-.267)@Ry(-.382)
            mount=grasp+Z*.04+X*.032-turn@V((-.101,-.166,.088))
        if no==8:
            turn=Rx(-.57)@Ry(.196)@Rz(-.44)
            mount=grasp-turn@V((-.122,-.167,.106))
        if no in (19,20):
            turn=Rz(-.98 if no==19 else -1.32)@Ry(-.184)@Rx(1.28)
            mount=grasp+Z*.076-turn@V((.109,.16,.152))
        if no==22:
            turn=Rx(-.053)@Ry(-.046)
            axis=V((.031,-.74,.61)).normalized()
            mount=grasp-turn@(V((-.29,.074,.094))+axis*.537)
        if no==27:
            turn=Rx(-.07)
            axis=V((0,-.98,.823)).normalized()
            mount=grasp-turn@(V((-.217,-.078,.054))+axis*.449)
        if no==23:
            turn=Rx(.07-math.atan2(.887,.52))
            mount=grasp-turn@V((0,-.887,.52)).normalized()*.321-turn@V((-.243,-.048,-.032))
        if no==30:
            turn=Rx(-math.atan2(.821,.571))
            mount=V((grasp.x,grasp.y,.7991-root.z))-turn@V((-.267,0,.048))
        rot['Loadout']=turn
    return root*sc,rot,pelvis.transposed()@mount*sc

def portrait_tracks(rig,h):
    root,rots,mount=portrait_pose(h)
    tracks={}
    basis={}
    for b in rig.data.bones:
        rest=b.matrix_local.to_3x3()
        rot=rots[b.name]
        if b.parent:rot=rots[b.parent.name].transposed()@rot
        q=(rest.inverted()@rot@rest).to_quaternion()
        name='pose.bones["'+b.name+'"].'
        tracks[name+'rotation_quaternion']=[tuple(q)]*2
        if b.name=='Loadout':
            shift=rest.inverted()@mount
            tracks[name+'location']=[tuple(shift)]*2
        if b.name=='Path':tracks[name+'location']=[tuple(rest.inverted()@root)]*2
        basis[b.name.replace('.','')]=[round(f,8) for f in (q.x,q.y,q.z,q.w)]
    return tracks,dict(mount=[round(i,8) for i in shift],root=[round(f,8) for f in (root.x,root.z,-root.y)],basis=basis)

def add_portrait(rig,h,preview=False):
    tracks,basis=portrait_tracks(rig,h)
    old=rig.animation_data.action if rig.animation_data else None
    label='Portrait  /  '+h['name']
    action=track_action(rig,label,tracks)
    action.use_fake_user=True
    action.asset_mark()
    action.asset_data.description=h['full']+' • inspection pose'
    if old and not preview:
        rig.animation_data.action=old
        rig.animation_data.action_slot=old.slots[0]
    return basis
