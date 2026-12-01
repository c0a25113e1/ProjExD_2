import os
import sys
import pygame as pg
import random
import time

WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))


DELTA ={pg.K_UP:(0,-5),
        pg.K_DOWN:(0,+5),
        pg.K_LEFT:(-5,0),
        pg.K_RIGHT:(5,0)
}

def check_bound(rct):
    """
    引数：こうかとんRect or 爆弾Rect
    戻り値：横方向・縦方向の真理値タプル（True：画面内/False：画面外）
    Rectオブジェクトのleft, right, top, bottomの値から画面内・外を判断する
    """
    yoko,tate =True,True
    if rct.left <0 or WIDTH < rct.right:
        yoko = False
    if rct.top <0 or HEIGHT < rct.bottom:
        tate = False
    return yoko, tate

def gameover(screen:pg.Surface) -> None:
    """
    1. 黒い矩形を描画するための空のSurfaceを作り，黒い矩形を描画する
    2. 1のSurfaceの透明度を設定する
    3. 白文字でGame Overと書かれたフォントSurfaceを作り，1のSurfaceにblitする
    4. こうかとん画像をロードし，こうかとんSurfaceを作り，1のSurfaceにblitする
    5. 1のSurfaceをscreen Surfaceにblitする
    6. pg.display.update()したら，time.sleep(5)する
    • 使い方：こうかとんと爆弾が衝突したら呼び出す 
    """
    gameover =pg.Surface((WIDTH,HEIGHT))
    pg.draw.rect(gameover, (0, 0, 0), (0, 0, WIDTH,HEIGHT))
    gameover.set_alpha(200) # 黒いSurfaceの透明度を設定する

    fonto = pg.font.Font (None, 80)
    txt = fonto.render("GAME OVER",True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))

    # 泣いているこうかとん画像をロードし，テキストの左右のRectを取得してblitする
    kk_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kk_rct_left = kk_img.get_rect(midright=(txt_rct.left - 20, txt_rct.centery)) #左のこうかとんつくる
    kk_rct_right = kk_img.get_rect(midleft=(txt_rct.right + 20, txt_rct.centery)) #右のこうかとんつくる
    gameover.blit(kk_img, kk_rct_left) #左を出す
    gameover.blit(kk_img, kk_rct_right) #右を出す
    gameover.blit(txt,txt_rct) #テキストを表示

    screen.blit(gameover, (0, 0)) #Surfaceをscreen Surfaceにblitする
    pg.display.update()
    time.sleep(5) #5秒待機

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    時間とともに拡大・加速する爆弾Surfaceのリストと加速度のリストを生成する
    引数：なし
    戻り値：爆弾Surfaceのリスト、加速度のリストのタプル
    """
    bb_imgs = []
    bb_accs = [a for a in range(1, 11)] # 加速度 1から10までのリスト

    for r in range(1, 11): 
        bb_img = pg.Surface((20 * r, 20 * r)) #
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r) # Surfaceの中央に赤い円を描画する
        bb_img.set_colorkey((0, 0, 0)) # Surfaceの黒色を透過させる
        bb_imgs.append(bb_img) # 作成した爆弾Surfaceをリストに追加する

    return bb_imgs, bb_accs # 爆弾画像リストと加速度リストを返す

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")  
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    # kk_img = pg.transform.rotozoom(pg.image.load("fig/mukuto.PNG"), 0, 0.09)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    clock = pg.time.Clock()
    tmr = 0

    # bb_img = pg.Surface ((20, 20)) #空のsurfaceの作成
    # pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10) #赤い円の描画
    # bb_img.set_colorkey((0, 0, 0)) #クロマキー
    # bb_rct = bb_img.get_rect()  # 爆弾Rectの取得
    bb_imgs, bb_accs = init_bb_imgs() # 爆弾画像と加速度のリストを取得する
    bb_img = bb_imgs[0] # 最初の爆弾画像を使用する
    bb_rct = bb_img.get_rect() # 爆弾Rectを取得する

    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期横座標
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期縦座標
    vx,vy = +5,+5 #爆弾の速度

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾がぶつかったら
            gameover(screen)
            return 
        screen.blit(bg_img, [0, 0]) 

        # tmrの値に応じて爆弾の大きさと加速度を変更する
        idx = min(tmr // 500, 9) # 500フレームごとに段階を上げる（最大9）
        bb_img = bb_imgs[idx] # 時間に応じた爆弾画像を選択する
        avx = vx * bb_accs[idx] # 横方向の速度に加速度を掛ける
        avy = vy * bb_accs[idx] # 縦方向の速度に加速度を掛ける
        bb_rct.width = bb_img.get_rect().width # Rectの横幅を画像に合わせる
        bb_rct.height = bb_img.get_rect().height # Rectの縦幅を画像に合わせる

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0] #x,y
        # if key_lst[pg.K_UP]: #pygameは下向きy軸
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5   
            # 辞書をfor文でまわせばifは一回だけですむ
        for key,mv in DELTA.items():
            if key_lst[key]:  # ==Trueと書かない keyがkey_lstにあれば
                sum_mv[0] += mv[0]  #横移動量
                sum_mv[1] += mv[1]  #縦移動量

        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True,True):
            kk_rct.move_ip(-sum_mv[0],-sum_mv[1])
        screen.blit(kk_img, kk_rct) #こうかとん

        bb_rct.move_ip(avx, avy) # 加速後の速度で爆弾を移動させる
        yoko, tate = check_bound(bb_rct) # 爆弾が画面外に出たか判定する
        yoko,tate =check_bound(bb_rct)
        if yoko == False:
            vx *= -1
        if tate == False:
            vy *= -1
        
        screen.blit(bb_img, bb_rct) #爆弾
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
"""
これは複数行の文字列
だよ
"""