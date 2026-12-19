"""Reproduce a stored draw, or return an unrecorded new hypothetical draw."""

import secrets


def resolve(sheet, row=None, roll=None):
    row = 1 + secrets.randbelow(20) if row is None else row
    roll = 1 + secrets.randbelow(100) if roll is None else roll
    assert 1 <= row <= 20 and 1 <= roll <= 100
    option = sheet.choices[row - 1]
    high = sheet.h if sheet.domain == "G" else -sheet.l
    if option == "A":
        magnitude = sheet.h if roll <= round(sheet.p * 100) else sheet.l
        change = (1 if sheet.domain == "G" else -1) * magnitude
    else:
        change = high - (row - 1) * (sheet.h - sheet.l) / 20
    return dict(
        session=sheet.session,
        sheet=sheet.sheet,
        row=row,
        roll=roll,
        choice=option,
        payoff=sheet.credit + change,
    )


def draw_session(session):
    assert len(session) == 50
    return resolve(session.sort_values("sheet").iloc[secrets.randbelow(50)])
