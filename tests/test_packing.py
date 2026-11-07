"""Testit pakkausalgoritmeille."""

from services.packing import pack_packages


def test_pakkaa_paketit_ilman_paallekkayksia() -> None:
    """EP-sijoitusten pitäisi tuottaa kaksi kelvollista rinnakkaista laatikkoa."""
    result = pack_packages(
        (10, 10, 10),
        [
            ("A", (5, 5, 5)),
            ("B", (5, 5, 5)),
        ],
    )

    assert result.unpacked_package_ids == []
    assert result.container_count == 1
    assert len(result.containers[0].placements) == 2
    assert result.containers[0].fill_rate == 0.25


def test_ffd_luo_uuden_kontin_kun_paketti_ei_ennaa_mahd_u() -> None:
    """Liian suuret paketit jäävät tulokseen, eikä niitä sijoiteta virheellisesti."""
    result = pack_packages(
        (4, 4, 4),
        [
            ("mahtuva", (4, 4, 2)),
            ("liian-suuri", (5, 1, 1)),
        ],
    )

    assert [placement.package_id for placement in result.containers[0].placements] == ["mahtuva"]
    assert result.unpacked_package_ids == ["liian-suuri"]


def test_ep_kokeilee_paketin_kaantamista() -> None:
    """Paketti voidaan sijoittaa, kun sen mitat sopivat vasta käännön jälkeen."""
    result = pack_packages(
        (3, 2, 2),
        [("kaannettava", (2, 3, 2))],
    )

    placement = result.containers[0].placements[0]
    assert placement.dimensions == (3, 2, 2)
    assert result.unpacked_package_ids == []
