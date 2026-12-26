from cards import Card
def cards():
    gym = Card("gym", "01 — СПОРТЗАЛ", "Фитнес-клуб «Атлет»", "АРТУР К.  ·  № 0147",
        [dict(x=40, big=147, label="ПОСЕЩЕНИЙ", t_on=0), dict(x=450, big=80, post="%", top="БОЛЬШЕ, ЧЕМ", label="ЛЮДЕЙ В КЛУБЕ", t_on=0)],
        share_t=None, divs=(410,))
    cof = Card("coffee", "02 — КОФЕЙНЯ", "Кофейня «Зерно»", "МАРИНА С.  ·  № 0212",
        [dict(x=40, big=212, label="ЧАШЕК КОФЕ", t_on=0), dict(x=450, big=10, top="ТОП", label="КОФЕМАНОВ\nГОРОДА", t_on=0)],
        divs=(410,))
    sch = Card("school", "03 — ОНЛАЙН-ШКОЛА", "Онлайн-школа «Рост»", "ДЕНИС А.  ·  № 0038",
        [dict(x=40, big=38, label="УРОКОВ", t_on=0, size=170), dict(x=300, big=12, label="ДОМАШЕК", t_on=0, size=170),
         dict(x=560, big=5, post="%", top="ТОП", label="ПОТОКА", t_on=0, size=170)], divs=(265, 525))
    return gym, cof, sch
if __name__ == "__main__":
    import cv2, numpy as np
    gym, cof, sch = cards()
    gym.share_t = 1.0
    ims = [gym.frame(1.3, 0), cof.frame(2, 0), sch.frame(2, 0)]
    cv2.imwrite("cards_prev.jpg", cv2.cvtColor(np.vstack(ims), cv2.COLOR_RGB2BGR)[::2, ::2])
