import json
from contextlib import nullcontext
from datetime import datetime, timezone as datetime_timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import DEFAULT, MagicMock, patch

import requests

from django.db.models import F
from django.test import RequestFactory, SimpleTestCase, TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from .models import folding_data as FoldingDataModel
from .models import Elastic_cutting_qty as ElasticCuttingQtyModel
from .models import elastic_cons as ElasticConsModel
from .models import Rope_cutting_data as RopeCuttingDataModel
from .views import (
    UserUnitPermissionView,
    assembly_process_stock_available,
    assembly_dependencies_satisfied,
    bundle_process_pairs,
    get_already_assembled_bundle_ids,
    get_eligible_assembly_bundle_ids,
    get_eligible_assembly_bundle_ids_for_processes,
    get_assembly_dependency_statuses,
    get_bundle_last_process,
    get_and_preparatory_processes,
    get_preparatory_stock_processes,
    calculate_kgs_bundle_weight,
    clear_neck_piping_stock,
    deduct_elastic_stock_for_bundles,
    prepare_kgs_stock_deduction,
    GetUnitDataAPIView,
    get_winding_colours,
    get_winding_cutting_sizes,
    get_rope_cutting_available_rolls,
    get_rope_assembly_bundles,
    get_kgs_assign_bundles,
    save_kgs_assign_bundles,
    deduct_rope_stock_for_bundles,
    get_winding_summary_details,
    delete_process_dependency,
    elastic_size_details,
    elastic_previous_cutting,
    get_elastic_assembly_bundles,
    get_elastic_delivery_print,
    save_elastic_delivery,
    portion_process,
    verify_elastic_assembly_bundles,
    SaveAssemblyAPIView,
    SaveAssemblySelectionView,
    save_elastic_cons,
    save_elastic_cutting_entry,
    save_process_dependency,
    save_rope_cutting_entry,
    scan_rope_assembly_bundle,
    save_winding_entry,
    split_process_descriptions,
    verify_process_dependency,
)


class RopeAssemblyBundleTests(SimpleTestCase):
    def test_rope_assembly_deducts_stock_for_exact_lot(self):
        bundle = SimpleNamespace(
            bundle_id="bundle-1",
            pc="5",
            color="Navy",
            size="M",
            lot="8",
        )
        stock_row = SimpleNamespace(pk=12, stock_qty=10)

        with (
            patch(
                "production_live_scan.views.rope_stock.objects.select_for_update"
            ) as stock_lock,
            patch("production_live_scan.views.rope_stock.objects.filter") as stock_update,
        ):
            stock_lock.return_value.filter.return_value.first.return_value = stock_row
            error, error_status = deduct_rope_stock_for_bundles(
                "JOB-1",
                "Top",
                "Unit A",
                [bundle],
            )

        self.assertIsNone(error)
        self.assertIsNone(error_status)
        stock_lock.return_value.filter.assert_called_once_with(
            job_no__iexact="JOB-1",
            topbottom__iexact="Top",
            color__iexact="Navy",
            size__iexact="M",
            lot_no=8,
            unit_name__iexact="Unit A",
        )
        stock_update.assert_called_once_with(pk=12)
        stock_update.return_value.update.assert_called_once_with(
            stock_qty=F("stock_qty") - 5
        )

    def test_rope_assembly_rejects_insufficient_lot_stock(self):
        bundle = SimpleNamespace(
            bundle_id="bundle-1",
            pc="5",
            color="Navy",
            size="M",
            lot="8",
        )
        stock_row = SimpleNamespace(pk=12, stock_qty=3)

        with (
            patch(
                "production_live_scan.views.rope_stock.objects.select_for_update"
            ) as stock_lock,
            patch("production_live_scan.views.rope_stock.objects.filter") as stock_update,
        ):
            stock_lock.return_value.filter.return_value.first.return_value = stock_row
            error, error_status = deduct_rope_stock_for_bundles(
                "JOB-1",
                "Top",
                "Unit A",
                [bundle],
            )

        self.assertEqual(error_status, 409)
        self.assertIn("available 3 pcs", error)
        stock_update.assert_not_called()

    def test_lists_unscanned_rope_bundles_for_selected_unit_job_and_top_bottom(self):
        request = APIRequestFactory().get(
            "/rope-assembly-bundles/",
            {"job_no": "JOB-1", "top_bottom": "Top", "unit": "4"},
        )
        entry = SimpleNamespace(
            id=42,
            jobno="JOB-1",
            topbottom="Top",
            unitname="Unit A",
            color="Navy",
            lotno="7",
            size="M",
        )
        details = [
            SimpleNamespace(
                id=61,
                s_no=1,
                bundle_qty=6,
                rope_cutting_data_id=entry,
            )
        ]

        with (
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch(
                "production_live_scan.views.Rope_cutting_data_details.objects.filter"
            ) as details_filter,
        ):
            unit_filter.return_value.values_list.return_value.first.return_value = "Unit A"
            details_filter.return_value.select_related.return_value.order_by.return_value = details
            response = get_rope_assembly_bundles(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["data"],
            [{
                "bundle_id": "61",
                "bdl_no": "1",
                "pc": 6,
                "size": "M",
                "color": "Navy",
                "lot": "7",
                "job_no": "JOB-1",
                "tb_name": "Top",
                "source": "rope",
            }],
        )
        details_filter.assert_called_once_with(
            rope_cutting_data_id__jobno__iexact="JOB-1",
            rope_cutting_data_id__topbottom__iexact="Top",
            rope_cutting_data_id__unitname__iexact="Unit A",
            scan=False,
        )

    def test_scanning_rope_bundle_marks_detail_and_adds_quantity_to_stock(self):
        request = APIRequestFactory().post(
            "/scan-rope-assembly-bundle/",
            {
                "bundle_id": "61",
                "job_no": "JOB-1",
                "top_bottom": "Top",
                "unit": "4",
            },
            format="json",
        )
        detail = MagicMock(
            id=61,
            scan=False,
            bundle_qty=6,
            rope_cutting_data_id=SimpleNamespace(
                jobno="JOB-1",
                topbottom="Top",
                color="Navy",
                size="M",
                lotno="7",
            ),
        )
        stock = MagicMock(pk=12, stock_qty=16)
        detail_query = MagicMock()
        detail_query.select_related.return_value.filter.return_value.first.return_value = detail
        stock_query = MagicMock()
        stock_query.filter.return_value.first.return_value = stock

        with (
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch(
                "production_live_scan.views.Rope_cutting_data_details.objects.select_for_update",
                return_value=detail_query,
            ),
            patch(
                "production_live_scan.views.rope_stock.objects.select_for_update",
                return_value=stock_query,
            ),
            patch("production_live_scan.views.rope_stock.objects.filter") as stock_update,
            patch("production_live_scan.views.rope_stock.objects.create") as stock_create,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            unit_filter.return_value.values_list.return_value.first.return_value = "Unit A"
            stock_update.return_value.update.return_value = 1
            response = scan_rope_assembly_bundle(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["stock_qty"], 16)
        self.assertTrue(detail.scan)
        detail.save.assert_called_once_with(update_fields=["scan"])
        stock_update.assert_called_once_with(pk=12)
        stock_update.return_value.update.assert_called_once_with(
            stock_qty=F("stock_qty") + 6
        )
        stock.refresh_from_db.assert_called_once_with(fields=["stock_qty"])
        stock_create.assert_not_called()

    def test_scanning_rope_bundle_creates_stock_when_no_matching_row_exists(self):
        request = APIRequestFactory().post(
            "/scan-rope-assembly-bundle/",
            {
                "bundle_id": "62",
                "job_no": "JOB-2",
                "top_bottom": "Bottom",
                "unit": "4",
            },
            format="json",
        )
        detail = MagicMock(
            id=62,
            scan=False,
            bundle_qty=4,
            rope_cutting_data_id=SimpleNamespace(
                jobno="JOB-2",
                topbottom="Bottom",
                color="Black",
                size="L",
                lotno="8",
            ),
        )
        detail_query = MagicMock()
        detail_query.select_related.return_value.filter.return_value.first.return_value = detail
        stock_query = MagicMock()
        stock_query.filter.return_value.first.return_value = None
        created_stock = MagicMock(pk=20, stock_qty=4)

        with (
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch(
                "production_live_scan.views.Rope_cutting_data_details.objects.select_for_update",
                return_value=detail_query,
            ),
            patch(
                "production_live_scan.views.rope_stock.objects.select_for_update",
                return_value=stock_query,
            ),
            patch(
                "production_live_scan.views.rope_stock.objects.create",
                return_value=created_stock,
            ) as stock_create,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            unit_filter.return_value.values_list.return_value.first.return_value = "Unit A"
            response = scan_rope_assembly_bundle(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["stock_qty"], 4)
        stock_create.assert_called_once_with(
            job_no="JOB-2",
            topbottom="Bottom",
            color="Black",
            size="L",
            lot_no=8,
            unit_name="Unit A",
            stock_qty=4,
        )
        detail.save.assert_called_once_with(update_fields=["scan"])


class KgsAssignBundleTests(SimpleTestCase):
    def test_lists_unscanned_details_for_online_machine_job_and_top_bottom(self):
        request = APIRequestFactory().get(
            "/api/kgs-assign/bundles/",
            {
                "machine_identity": "M-9",
                "unit_id": 1,
                "line_id": 2,
                "date": "2026-12-10",
            },
        )
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        machine = SimpleNamespace(id=9, Identity="M-9")
        unit = SimpleNamespace(id=1, name="Unit A")
        online_allocation = SimpleNamespace(status=True, jobno="JOB-1", top_bottom="Top")
        detail = SimpleNamespace(
            id=101,
            roll_no="ROLL-1",
            color="Navy",
            lotno="7",
            fabric="Cotton",
            wgt_kg=Decimal("1.2500"),
            folding_data_id=SimpleNamespace(
                color="Navy",
                lotno="7",
                size="M",
                folding_part="Neck",
            ),
        )

        with (
            patch("production_live_scan.views.machine_details.objects.filter") as machine_filter,
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch("production_live_scan.views.Line.objects.filter") as line_filter,
            patch("production_live_scan.views.MachineAllocation.objects.filter") as machine_line_filter,
            patch("production_live_scan.views.emp_allocate.objects.filter") as allocation_filter,
            patch("production_live_scan.views.folding_data_details.objects.filter") as details_filter,
        ):
            machine_filter.return_value.first.return_value = machine
            unit_filter.return_value.first.return_value = unit
            line_filter.return_value.exists.return_value = True
            machine_line_filter.return_value.order_by.return_value.first.return_value = SimpleNamespace(
                unit_id=1,
                line_id=2,
            )
            allocation_filter.return_value.order_by.return_value.first.return_value = online_allocation
            details_filter.return_value.select_related.return_value.order_by.return_value = [detail]

            response = get_kgs_assign_bundles(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["job_no"], "JOB-1")
        self.assertEqual(response.data["top_bottom"], "Top")
        self.assertEqual(response.data["bundles"][0]["id"], 101)
        self.assertEqual(response.data["bundles"][0]["wgt_kg"], "1.2500")
        details_filter.assert_called_once_with(
            folding_data_id__jobno__iexact="JOB-1",
            folding_data_id__topbottom_des__iexact="Top",
            folding_data_id__unitname__iexact="Unit A",
            kgs_scan=False,
        )

    def test_scanning_bundles_adds_decimal_weight_and_marks_them_unavailable(self):
        request = APIRequestFactory().post(
            "/api/kgs-assign/save/",
            {
                "machine_identity": "M-9",
                "unit_id": 1,
                "date": "2026-12-10",
                "detail_ids": [101, 102, 103],
            },
            format="json",
        )
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        machine = SimpleNamespace(id=9, Identity="M-9")
        unit = SimpleNamespace(id=1, name="Unit A")
        online_allocation = SimpleNamespace(
            status=True,
            jobno="JOB-1",
            top_bottom="Top",
        )
        parent = SimpleNamespace(color="Navy", lotno="7", folding_part="Neck")
        details = [
            MagicMock(
                id=101,
                wgt_kg=Decimal("1.2500"),
                color="Navy",
                lotno="7",
                folding_data_id=parent,
            ),
            MagicMock(
                id=102,
                wgt_kg=Decimal("2.5000"),
                color="Navy",
                lotno="7",
                folding_data_id=parent,
            ),
            MagicMock(
                id=103,
                wgt_kg=Decimal("0.5000"),
                color="Black",
                lotno="8",
                folding_data_id=SimpleNamespace(
                    color="Black",
                    lotno="8",
                    folding_part="Piping",
                ),
            ),
        ]
        existing_stock = MagicMock(stock_kg=Decimal("100.0000"))

        with (
            patch("production_live_scan.views.machine_details.objects.filter") as machine_filter,
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch("production_live_scan.views.Line.objects.filter") as line_filter,
            patch("production_live_scan.views.MachineAllocation.objects.filter") as machine_line_filter,
            patch("production_live_scan.views.emp_allocate.objects.filter") as allocation_filter,
            patch("production_live_scan.views.folding_data_details.objects.select_for_update") as detail_lock,
            patch("production_live_scan.views.neck_piping_stock.objects.select_for_update") as stock_lock,
            patch("production_live_scan.views.neck_piping_stock.objects.create") as stock_create,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            machine_filter.return_value.first.return_value = machine
            unit_filter.return_value.first.return_value = unit
            line_filter.return_value.exists.return_value = True
            machine_line_filter.return_value.order_by.return_value.first.return_value = SimpleNamespace(
                unit_id=1,
                line_id=2,
            )
            allocation_filter.return_value.order_by.return_value.first.return_value = online_allocation
            detail_lock.return_value.filter.return_value.select_related.return_value.order_by.return_value = details
            stock_lock.return_value.filter.return_value.first.side_effect = [existing_stock, None]

            response = save_kgs_assign_bundles(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_kg"], "4.2500")
        self.assertEqual(existing_stock.stock_kg, Decimal("103.7500"))
        existing_stock.save.assert_called_once_with(update_fields=["stock_kg"])
        stock_lock.return_value.filter.assert_any_call(
            job_no__iexact="JOB-1",
            topbottom__iexact="Top",
            color__iexact="Navy",
            folding_part__iexact="Neck",
            lot_no=7,
            unit_name__iexact="Unit A",
            machine__iexact="M-9",
            machine_id=9,
        )
        stock_create.assert_called_once_with(
            job_no="JOB-1",
            topbottom="Top",
            color="Black",
            folding_part="Piping",
            stock_kg=Decimal("0.5000"),
            lot_no=8,
            unit_name="Unit A",
            machine="M-9",
            machine_id=9,
        )
        for detail in details:
            self.assertTrue(detail.kgs_scan)
            detail.save.assert_called_once_with(update_fields=["kgs_scan"])


class ElasticAssemblyBundleTests(SimpleTestCase):
    def test_lists_unscanned_elastic_bundles_with_assembly_display_fields(self):
        request = APIRequestFactory().get(
            "/elastic-assembly-bundles/",
            {"job_no": "ORD-1", "top_bottom": "SHORTS"},
        )
        bundles = [{
            "bdl_id": 41,
            "bdl_no": "B-41",
            "bdl_qty": "12",
            "size": "M",
            "entry_no__color": "BLACK",
        }]

        with patch(
            "production_live_scan.views.Elastic_cutting_qty_details.objects.filter"
        ) as details_filter:
            details_filter.return_value.order_by.return_value.values.return_value = bundles

            response = get_elastic_assembly_bundles(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["data"],
            [{
                "bundle_id": "41",
                "bdl_id": 41,
                "bdl_no": "B-41",
                "pc": "12",
                "size": "M",
                "color": "BLACK",
                "job_no": "ORD-1",
                "tb_name": "SHORTS",
                "source": "elastic",
            }],
        )
        details_filter.assert_called_once_with(
            entry_no__order_no__iexact="ORD-1",
            entry_no__topbottom__iexact="SHORTS",
            elastic_scan=False,
            delivery=True,
        )

    def test_verify_marks_only_requested_elastic_bundles_scanned(self):
        request = APIRequestFactory().post(
            "/verify-elastic-assembly-bundles/",
            {
                "job_no": "ORD-1",
                "top_bottom": "SHORTS",
                "unit": 4,
                "bundle_ids": ["41"],
            },
            format="json",
        )
        selected_bundle = SimpleNamespace(
            bdl_id=41,
            bdl_qty="20",
            size="M",
            entry_no=SimpleNamespace(color="BLACK"),
        )
        existing_stock = SimpleNamespace(pk=7, stock_qty=100)
        with (
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
            patch(
                "production_live_scan.views.Elastic_cutting_qty_details.objects.select_for_update"
            ) as select_for_update,
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch("production_live_scan.views.elastic_stock.objects.select_for_update") as stock_lock,
            patch("production_live_scan.views.elastic_stock.objects.filter") as stock_filter,
        ):
            unit_filter.return_value.values_list.return_value.first.return_value = "Unit-4"
            eligible_details = select_for_update.return_value.filter.return_value
            eligible_details.select_related.return_value = [selected_bundle]
            eligible_details.update.return_value = 1
            stock_lock.return_value.filter.return_value.first.return_value = existing_stock

            response = verify_elastic_assembly_bundles(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["updated"], 1)
        self.assertTrue(response.data["scan_date"])
        eligible_details.update.assert_called_once()
        update_fields = eligible_details.update.call_args.kwargs
        self.assertTrue(update_fields["elastic_scan"])
        self.assertIsNotNone(update_fields["scan_date"])
        stock_lock.return_value.filter.assert_called_once_with(
            job_no__iexact="ORD-1",
            topbottom__iexact="SHORTS",
            size__iexact="M",
            color__iexact="BLACK",
            unit_name__iexact="Unit-4",
        )
        stock_filter.assert_called_once_with(pk=7)
        stock_filter.return_value.update.assert_called_once()
        self.assertEqual(
            str(stock_filter.return_value.update.call_args.kwargs["stock_qty"]),
            "F(stock_qty) + Value(20)",
        )

    def test_elastic_process_is_rejected_by_assembly_save(self):
        request = SimpleNamespace(
            data={
                "emp_code": "EMP-1",
                "machine_id": 7,
                "allocate_id": 9,
                "job_no": "ORD-1",
                "seq": "Elastic Attach",
                "top_bottom": "SHORTS",
                "unit": 4,
                "line": 2,
                "bundle_ids": ["123"],
                "date": "2026-12-01T10:00:00+05:30",
                "entry_mode": "scan",
            }
        )
        allocation_query = MagicMock()
        allocation_query.filter.return_value = allocation_query
        allocation_query.first.return_value = SimpleNamespace(seq="Elastic Attach", date=None)

        with (
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch("production_live_scan.views.Line.objects.filter") as line_filter,
            patch("production_live_scan.views.emp_allocate.objects.select_related") as allocations,
            patch("production_live_scan.views.dependency.objects.filter") as process_filter,
            patch(
                "production_live_scan.views.get_eligible_assembly_bundle_ids_for_processes"
            ) as get_eligible_bundles,
        ):
            unit_filter.return_value.first.return_value = SimpleNamespace(id=4)
            line_filter.return_value.first.return_value = SimpleNamespace(id=2)
            allocations.return_value.filter.return_value = allocation_query
            process_filter.return_value.values_list.return_value = ["Elastic"]

            response = SaveAssemblyAPIView().post(request)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["error"], "Elastic bundles cannot be saved to Assembly.")
        get_eligible_bundles.assert_not_called()


class AssemblyProcessSequenceTests(SimpleTestCase):
    @patch(
        "production_live_scan.views.get_and_preparatory_processes",
        return_value=["Preparatory dependency"],
    )
    @patch("production_live_scan.views.bundle_transfer.objects.filter")
    @patch("production_live_scan.views.Assembly_data.objects.filter")
    @patch("production_live_scan.views.dependency.objects.filter")
    def test_preparatory_and_dependency_is_skipped_for_assembly_eligibility(
        self,
        dependency_filter,
        assembly_filter,
        transfer_filter,
        _preparatory_processes,
    ):
        process_dependency = SimpleNamespace(
            verify=True,
            and_or=True,
            or_only=False,
            data_entries=MagicMock(),
        )
        process_dependency.data_entries.values_list.return_value = [
            ("Assembly dependency", True, False),
            ("Preparatory dependency", True, False),
        ]
        process_query = MagicMock()
        process_query.filter.return_value = process_query
        process_query.order_by.return_value.first.return_value = process_dependency
        dependency_filter.return_value = process_query

        completed_query = MagicMock()
        completed_query.filter.return_value = completed_query
        completed_query.values_list.return_value = [
            ("bundle-1", "Assembly dependency")
        ]
        assembly_filter.return_value = completed_query

        transferred_query = MagicMock()
        transferred_query.filter.return_value = transferred_query
        transferred_query.none.return_value = transferred_query
        transferred_query.values_list.return_value = []
        transfer_filter.return_value = transferred_query

        with patch(
            "production_live_scan.views.neck_rip_data.objects.filter"
        ) as rib_filter:
            rib_filter.return_value.values_list.return_value = []
            result = get_eligible_assembly_bundle_ids(
                "J7123A",
                "Current assembly process",
                "Pant",
            )

        self.assertEqual(result, (True, {"bundle-1"}, None))

    def test_stock_requires_dependencies_complete_and_current_process_pending(self):
        dependency = {"top shoulder attach"}

        self.assertTrue(assembly_process_stock_available(
            {"top shoulder attach"},
            "Top Neck Rib Attach",
            dependency,
            set(),
        ))
        self.assertFalse(assembly_process_stock_available(
            set(),
            "Top Neck Rib Attach",
            dependency,
            set(),
        ))
        self.assertFalse(assembly_process_stock_available(
            {"top shoulder attach", "top neck rib attach"},
            "Top Neck Rib Attach",
            dependency,
            set(),
        ))


    def test_and_dependency_and_one_or_dependency_are_both_required(self):
        and_dependencies = {"top 2nd shoulder attach"}
        or_dependencies = {
            "top 1st shoulder attach",
            "top neck piping attach",
        }

        self.assertTrue(assembly_dependencies_satisfied(
            {
                "top 2nd shoulder attach",
                "top neck piping attach",
            },
            and_dependencies,
            or_dependencies,
        ))
        self.assertTrue(assembly_dependencies_satisfied(
            {
                "top 2nd shoulder attach",
                "top 1st shoulder attach",
            },
            and_dependencies,
            or_dependencies,
        ))
        self.assertFalse(assembly_dependencies_satisfied(
            {"top neck piping attach"},
            and_dependencies,
            or_dependencies,
        ))
        self.assertFalse(assembly_dependencies_satisfied(
            {"top 2nd shoulder attach"},
            and_dependencies,
            or_dependencies,
        ))

    def test_split_process_descriptions_trims_and_deduplicates(self):
        self.assertEqual(
            split_process_descriptions(
                " Shorts Side Pocket Attach, Shorts Pocket Dummy Stitch, Shorts Side Pocket Attach "
            ),
            ["Shorts Side Pocket Attach", "Shorts Pocket Dummy Stitch"],
        )

    def test_bundle_process_pairs_create_separate_entries_per_sequence(self):
        bundles = ["bundle-1", "bundle-2"]

        self.assertEqual(
            bundle_process_pairs(
                bundles,
                "Shorts FrontRise Attach, Shorts Back Rise Attach",
            ),
            [
                ("bundle-1", "Shorts FrontRise Attach"),
                ("bundle-1", "Shorts Back Rise Attach"),
                ("bundle-2", "Shorts FrontRise Attach"),
                ("bundle-2", "Shorts Back Rise Attach"),
            ],
        )

    @patch("production_live_scan.views.get_eligible_assembly_bundle_ids")
    def test_eligible_bundles_are_combined_across_processes(self, get_eligible):
        get_eligible.side_effect = [
            (True, {"bundle-1"}, None),
            (True, {"bundle-2"}, None),
        ]

        result = get_eligible_assembly_bundle_ids_for_processes(
            "J7123A",
            "Shorts Side Pocket Attach, Shorts Pocket Dummy Stitch",
            "Shorts",
        )

        self.assertEqual(result, (True, {"bundle-1", "bundle-2"}, None))
        self.assertEqual(
            [call.args[1] for call in get_eligible.call_args_list],
            ["Shorts Side Pocket Attach", "Shorts Pocket Dummy Stitch"],
        )

    @patch("production_live_scan.views.get_eligible_assembly_bundle_ids")
    def test_unrestricted_process_includes_all_bundles(self, get_eligible):
        get_eligible.side_effect = [
            (True, {"bundle-1"}, None),
            (True, None, None),
        ]

        result = get_eligible_assembly_bundle_ids_for_processes(
            "J7123A",
            "Shorts Side Pocket Attach, Shorts Pocket Dummy Stitch",
            "Shorts",
        )

        self.assertEqual(result, (True, None, None))

    @patch("production_live_scan.views.get_eligible_assembly_bundle_ids")
    def test_unverified_process_is_skipped_while_verified_process_is_validated(
        self,
        get_eligible,
    ):
        get_eligible.side_effect = [
            (True, set(), None),
            (True, {"bundle-verified"}, None),
        ]

        result = get_eligible_assembly_bundle_ids_for_processes(
            "J7123A",
            "Process without verified dependency, Verified process",
            "Top",
        )

        self.assertEqual(result, (True, {"bundle-verified"}, None))

    @patch("production_live_scan.views.dependency.objects.filter")
    def test_process_without_dependency_does_not_raise_unverified_error(
        self,
        dependency_filter,
    ):
        dependency_filter.return_value.filter.return_value.order_by.return_value.first.return_value = None

        result = get_eligible_assembly_bundle_ids(
            "J7123A",
            "Process without dependency",
            "Top",
        )

        self.assertEqual(result, (True, set(), None))

    @patch("production_live_scan.views.dependency.objects.filter")
    def test_process_with_unverified_dependency_is_skipped(
        self,
        dependency_filter,
    ):
        dependency_filter.return_value.filter.return_value.order_by.return_value.first.return_value = (
            SimpleNamespace(verify=False)
        )

        result = get_eligible_assembly_bundle_ids(
            "J7123A",
            "Unverified process",
            "Top",
        )

        self.assertEqual(result, (True, set(), None))

    @patch("production_live_scan.views.dependency.objects.filter")
    def test_dependency_statuses_report_verified_and_unverified_processes(
        self,
        dependency_filter,
    ):
        dependency_filter.return_value.filter.return_value.order_by.return_value.first.side_effect = [
            SimpleNamespace(verify=True),
            SimpleNamespace(verify=False),
        ]

        statuses = get_assembly_dependency_statuses(
            "J7123A",
            "Verified process, Unverified process",
            "Top",
        )

        self.assertEqual(
            statuses,
            [
                {"process": "Verified process", "verified": True},
                {"process": "Unverified process", "verified": False},
            ],
        )


class PreparatoryStockTests(SimpleTestCase):
    def test_only_and_dependencies_marked_preparatory_are_returned(self):
        process_dependency = SimpleNamespace(and_or=True)
        process_dependency.data_entries = MagicMock()
        process_dependency.data_entries.values_list.return_value = [
            ("Assembly dependency", True, False),
            ("Preparatory dependency", True, False),
            ("OR dependency", False, True),
        ]
        process_query = MagicMock()
        process_query.order_by.return_value.first.return_value = process_dependency
        preparatory_query = MagicMock()
        preparatory_query.values_list.return_value = ["Preparatory dependency"]

        with patch(
            "production_live_scan.views.dependency.objects.filter",
            side_effect=[process_query, preparatory_query],
        ):
            processes = get_and_preparatory_processes(
                "J7123A",
                "Current assembly process",
            )

        self.assertEqual(processes, ["Preparatory dependency"])

    def test_rope_part_is_detected_as_a_preparatory_stock_process(self):
        dependency_query = MagicMock()
        dependency_query.filter.return_value.values.return_value = [{
            "process_des": "Rope Prep",
            "part": "Rope",
        }]

        with patch(
            "production_live_scan.views.dependency.objects.filter",
            return_value=dependency_query,
        ):
            result = get_preparatory_stock_processes(
                "J7123A",
                "Pant",
                ["Rope Prep"],
            )

        self.assertEqual(result, (set(), set(), {"rope prep"}))

    def deduct_stock(self, stock_qty):
        bundle = SimpleNamespace(
            bundle_id="bundle-1",
            pc=20,
            color="Navy",
            size="M",
        )
        stock = SimpleNamespace(pk=11, stock_qty=stock_qty)

        with (
            patch(
                "production_live_scan.views.elastic_stock.objects.select_for_update"
            ) as stock_rows,
            patch("production_live_scan.views.elastic_stock.objects.filter") as update_rows,
        ):
            stock_rows.return_value.filter.return_value.first.return_value = stock
            result = deduct_elastic_stock_for_bundles(
                "J7123A",
                "Pant",
                "unit-4",
                [bundle],
            )

        return result, update_rows

    def test_deduction_subtracts_bundle_pieces_from_stock(self):
        result, update_rows = self.deduct_stock(stock_qty=100)

        self.assertEqual(result, (None, None))
        update_rows.return_value.update.assert_called_once_with(
            stock_qty=F("stock_qty") - 20
        )

    def test_insufficient_stock_is_not_deducted(self):
        result, update_rows = self.deduct_stock(stock_qty=10)

        self.assertIn("Insufficient Elastic stock", result[0])
        self.assertEqual(result[1], 409)
        update_rows.assert_not_called()


class KgsAssemblyStockTests(SimpleTestCase):
    def test_bundle_weight_uses_piece_weight_and_piece_count(self):
        weight = calculate_kgs_bundle_weight(
            {"bundle_id": "bundle-1", "size": "M", "pc": 20},
            {"m": Decimal("12.5")},
        )

        self.assertEqual(weight, Decimal("0.2500"))

    def prepare_deduction(self, stock_rows):
        bundle = {
            "bundle_id": "bundle-1",
            "size": "M",
            "pc": 20,
            "color": "Navy",
            "lot": "8",
        }
        with (
            patch(
                "production_live_scan.views.get_kgs_pcswgt_by_size",
                return_value={"m": Decimal("12.5")},
            ),
            patch(
                "production_live_scan.views.get_neck_piping_stock_rows",
                return_value=stock_rows,
            ),
        ):
            return prepare_kgs_stock_deduction(
                [bundle],
                "J7123A",
                "Pant",
                "unit-4",
                7,
                "Machine-7",
                "Folding Part",
            )

    def test_missing_kgs_stock_rejects_bundle(self):
        deduction, error, error_status = self.prepare_deduction([])

        self.assertIsNone(deduction)
        self.assertIn("Insufficient Kgs stock", error)
        self.assertEqual(error_status, 409)

    def test_insufficient_kgs_stock_rejects_bundle(self):
        stock = SimpleNamespace(
            pk=11,
            color="Navy",
            lot_no=8,
            stock_kg=Decimal("0.1000"),
        )

        deduction, error, error_status = self.prepare_deduction([stock])

        self.assertIsNone(deduction)
        self.assertIn("need 0.2500 kg", error)
        self.assertEqual(error_status, 409)

    def clear_stock_request(self, password):
        return APIRequestFactory().post(
            "/production_live_scan/clear-neck-piping-stock/",
            {
                "password": password,
                "job_no": "J7123A",
                "top_bottom": "Pant",
                "process_des": "Assembly",
                "unit": 4,
                "machine_id": 7,
                "color": "Navy",
                "lot": "8",
            },
            format="json",
        )

    def test_stock_clear_rejects_an_invalid_password(self):
        response = clear_neck_piping_stock(self.clear_stock_request("wrong"))

        self.assertEqual(response.status_code, 403)

    def test_stock_clear_zeroes_only_the_matching_neck_piping_rows(self):
        stock_row = SimpleNamespace(id=11)
        machine = SimpleNamespace(id=7, Identity="Machine-7")
        process_dependency = SimpleNamespace(include_wgt=True, kgs_part="Folding Part")
        with (
            patch(
                "production_live_scan.views.get_process_dependency",
                return_value=process_dependency,
            ),
            patch(
                "production_live_scan.views.get_unit_name_for_code",
                return_value="unit-4",
            ),
            patch(
                "production_live_scan.views.machine_details.objects.filter"
            ) as machine_query,
            patch(
                "production_live_scan.views.neck_piping_stock.objects.select_for_update"
            ) as stock_query,
            patch(
                "production_live_scan.views.neck_piping_stock.objects.filter"
            ) as stock_update_query,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            machine_query.return_value.first.return_value = machine
            stock_query.return_value.filter.return_value = [stock_row]
            stock_update_query.return_value.update.return_value = 1

            response = clear_neck_piping_stock(self.clear_stock_request("12345"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["cleared_rows"], 1)
        stock_query.return_value.filter.assert_called_once_with(
            job_no__iexact="J7123A",
            topbottom__iexact="Pant",
            color__iexact="Navy",
            lot_no=8,
            unit_name__iexact="unit-4",
            machine__iexact="Machine-7",
            machine_id=7,
            folding_part__iexact="Folding Part",
        )
        stock_update_query.return_value.update.assert_called_once_with(
            stock_kg=Decimal("0")
        )


class AssemblySavePreparatoryStockTests(SimpleTestCase):
    def save_with_stock_result(self, stock_result, stock_part="Elastic", emp_type="S"):
        lot = "2" if stock_part == "Neck Rib" else "8" if stock_part == "Rope" else "LOT-1"
        request = SimpleNamespace(
            data={
                "emp_code": "EMP-1",
                "machine_id": 7,
                "allocate_id": 9,
                "job_no": "J7123A",
                "seq": "Current assembly process",
                "top_bottom": "Pant",
                "unit": 4,
                "line": 2,
                "bundle_ids": ["bundle-1"],
                "date": "2026-12-01T10:00:00+05:30",
                "entry_mode": "scan",
            }
        )
        bundle = SimpleNamespace(
            bundle_id="bundle-1",
            job_no="J7123A",
            tb_id=1,
            tb_name="Pant",
            bdl_no="1",
            mbud="mbud-1",
            size="M",
            size_id=1,
            color="Navy",
            pc=20,
            entry_date=datetime.now(),
            scan=False,
            lot=lot,
        )
        allocation_query = MagicMock()
        allocation_query.filter.return_value = allocation_query
        allocation_query.first.return_value = SimpleNamespace(
            seq="Current assembly process",
            machine=SimpleNamespace(id=7, Identity="MC-1"),
            date=None,
            emp_type=emp_type,
        )
        input_queryset = MagicMock()
        input_queryset.filter.return_value = input_queryset
        input_queryset.exclude.return_value = input_queryset
        input_queryset.__iter__.return_value = iter([bundle])
        parts_queryset = MagicMock()
        parts_queryset.__iter__.return_value = iter(["Assembly"])
        parts_queryset.first.return_value = 1
        neck_stock_row = SimpleNamespace(pk=42, stock_qty=100)

        with (
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch("production_live_scan.views.Line.objects.filter") as line_filter,
            patch("production_live_scan.views.emp_allocate.objects.select_related") as allocations,
            patch("production_live_scan.views.dependency.objects.filter") as process_filter,
            patch(
                "production_live_scan.views.get_and_preparatory_processes",
                return_value=["Preparatory process"],
            ),
            patch(
                "production_live_scan.views.get_preparatory_stock_processes",
                return_value=(
                    ({"preparatory process"}, set(), set())
                    if stock_part == "Neck Rib"
                    else (set(), set(), {"preparatory process"})
                    if stock_part == "Rope"
                    else (set(), {"preparatory process"}, set())
                ),
            ),
            patch(
                "production_live_scan.views.get_eligible_assembly_bundle_ids_for_processes",
                return_value=(True, None, None),
            ),
            patch(
                "production_live_scan.views.Elastic_cutting_qty_details.objects.filter"
            ) as elastic_bundle_filter,
            patch(
                "production_live_scan.views.get_already_assembled_bundle_ids",
                return_value=set(),
            ),
            patch(
                "production_live_scan.views.get_transfer_unit_and_line",
                return_value=(None, None),
            ),
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
            patch(
                "production_live_scan.views.unit_input.objects.select_for_update"
            ) as input_rows,
            patch("production_live_scan.views.Assembly_data.objects.filter") as assembly_filter,
            patch("production_live_scan.views.Assembly_data.objects.bulk_create") as assembly_create,
            patch(
                "production_live_scan.views.neck_rip_data.objects.select_for_update"
            ) as neck_rows,
            patch(
                "production_live_scan.views.neck_rip_stock.objects.select_for_update"
            ) as neck_stock_lock,
            patch("production_live_scan.views.neck_rip_stock.objects.filter") as neck_stock_update,
            patch("production_live_scan.views.Msizes.objects.filter", return_value=[]),
            patch(
                "production_live_scan.views.get_elastic_stock_by_color_size",
                return_value=("unit-4", {}),
            ),
            patch(
                "production_live_scan.views.deduct_elastic_stock_for_bundles",
                return_value=stock_result,
            ) as deduct_stock,
            patch.multiple(
                "production_live_scan.views",
                get_rope_stock_by_color_size_lot=DEFAULT,
                deduct_rope_stock_for_bundles=DEFAULT,
                prepare_kgs_stock_deduction=MagicMock(return_value=(None, None, None)),
            ) as rope_stock_mocks,
        ):
            unit_filter.return_value.first.return_value = SimpleNamespace(id=4, name="Unit-4")
            line_filter.return_value.first.return_value = SimpleNamespace(id=2)
            allocations.return_value.filter.return_value = allocation_query
            process_filter.return_value.values_list.return_value = parts_queryset
            elastic_bundle_filter.return_value.exists.return_value = False
            rope_stock_mocks["get_rope_stock_by_color_size_lot"].return_value = (
                "unit-4",
                {},
            )
            deduct_rope_stock = rope_stock_mocks["deduct_rope_stock_for_bundles"]
            deduct_rope_stock.return_value = stock_result
            input_rows.return_value.filter.return_value = input_queryset
            assembly_filter.return_value.order_by.return_value.values.return_value = []
            neck_rows.return_value.filter.return_value.values.return_value = []
            neck_stock_lock.return_value.filter.return_value.first.return_value = neck_stock_row

            response = SaveAssemblyAPIView().post(request)

        return (
            response,
            deduct_stock,
            assembly_create,
            neck_stock_lock,
            neck_stock_update,
            deduct_rope_stock,
        )

    def test_assembly_save_deducts_prep_stock(self):
        response, deduct_stock, assembly_create, _, _, _ = self.save_with_stock_result(
            (None, None)
        )

        self.assertEqual(response.status_code, 200)
        deduct_stock.assert_called_once()
        assembly_create.assert_called_once()

    def saved_contract_id(self, emp_type):
        with (
            patch("production_live_scan.views.Cont_employee.objects.using") as contract_source,
        ):
            lookup = contract_source.return_value.filter.return_value
            lookup.values_list.return_value.first.return_value = 918
            response, _, assembly_create, _, _, _ = self.save_with_stock_result(
                (None, None), emp_type=emp_type
            )

        self.assertEqual(response.status_code, 200)
        rows = assembly_create.call_args.args[0]
        self.assertTrue(rows)
        return {row.contract_id for row in rows}

    def test_contract_employee_saves_contract_id(self):
        self.assertEqual(self.saved_contract_id("C"), {918})

    def test_shift_employee_saves_no_contract_id(self):
        self.assertEqual(self.saved_contract_id("S"), {None})

    def test_assembly_save_does_not_save_when_prep_stock_is_insufficient(self):
        response, deduct_stock, assembly_create, _, _, _ = self.save_with_stock_result(
            ("Insufficient Elastic stock.", 409)
        )

        self.assertEqual(response.status_code, 409)
        deduct_stock.assert_called_once()
        assembly_create.assert_not_called()

    def test_neck_rib_prep_deducts_neck_rib_stock_not_elastic(self):
        response, deduct_elastic, assembly_create, neck_stock_lock, neck_stock_update, deduct_rope = (
            self.save_with_stock_result((None, None), stock_part="Neck Rib")
        )

        self.assertEqual(response.status_code, 200)
        deduct_elastic.assert_not_called()
        neck_stock_lock.return_value.filter.assert_called_once_with(
            job_no__iexact="J7123A",
            topbottom__iexact="Pant",
            color__iexact="Navy",
            size__iexact="M",
            lot_no=2,
            unit_name__iexact="Unit-4",
        )
        neck_stock_update.return_value.update.assert_called_once()
        deduct_rope.assert_not_called()
        assembly_create.assert_called_once()

    def test_rope_prep_deducts_rope_stock_instead_of_elastic(self):
        response, deduct_elastic, assembly_create, _, _, deduct_rope = (
            self.save_with_stock_result((None, None), stock_part="Rope")
        )

        self.assertEqual(response.status_code, 200)
        deduct_elastic.assert_not_called()
        deduct_rope.assert_called_once()
        assembly_create.assert_called_once()

    def test_rope_prep_does_not_save_when_rope_stock_is_insufficient(self):
        response, _, assembly_create, _, _, deduct_rope = (
            self.save_with_stock_result(("Insufficient Rope stock.", 409), stock_part="Rope")
        )

        self.assertEqual(response.status_code, 409)
        deduct_rope.assert_called_once()
        assembly_create.assert_not_called()


class SaveWindingEntryTests(SimpleTestCase):
    def setUp(self):
        self.payload = {
            "unit": "Unit A",
            "jobNo": "JOB-1",
            "topBott": "Top",
            "emp_id": "EMP-1",
            "colourCombo": "Navy",
            "foldingParts": "Body",
            "fabricColour": "Navy",
            "lotNo": "LOT-1",
            "size": "M",
            "reqKg": "1.2990",
            "reqMtr": "10.0000",
            "prevKg": "0.0000",
            "scannedRoll": {
                "rollNo": "ROLL-1",
                "colour": "Navy",
                "lot": "LOT-1",
                "fabricType": "Cotton",
                "stockKg": "2.0000",
                "stockMtr": "20.0000",
            },
            "windingDetails": [{"w_id": 2, "wgtKg": "1.2990", "mtrs": "5.0000"}],
        }

    def test_employee_id_is_required_before_saving(self):
        payload = {**self.payload, "emp_id": ""}
        request = RequestFactory().post(
            "/api/winding/save/",
            data=json.dumps(payload),
            content_type="application/json",
        )

        response = save_winding_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("Employee ID is required", json.loads(response.content)["error"])

    def test_rejects_winding_weight_above_required_kg(self):
        payload = {
            **self.payload,
            "windingDetails": [{"wgtKg": "1.2991", "mtrs": "5.0000"}],
        }
        request = RequestFactory().post(
            "/api/winding/save/",
            data=json.dumps(payload),
            content_type="application/json",
        )

        response = save_winding_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("Required Kg", json.loads(response.content)["error"])

    def test_rejects_winding_weight_above_stock_kg(self):
        payload = {
            **self.payload,
            "reqKg": "2.0000",
            "scannedRoll": {**self.payload["scannedRoll"], "stockKg": "1.2990"},
            "windingDetails": [{"wgtKg": "1.2991", "mtrs": "5.0000"}],
        }
        request = RequestFactory().post(
            "/api/winding/save/",
            data=json.dumps(payload),
            content_type="application/json",
        )

        response = save_winding_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("Stock Kg", json.loads(response.content)["error"])

    @patch("production_live_scan.views.folding_data_details.objects.bulk_create")
    @patch("production_live_scan.views.folding_data_details.objects.filter")
    @patch("production_live_scan.views.folding_data.objects.create")
    @patch("production_live_scan.views.transaction.atomic", return_value=nullcontext())
    @patch("production_live_scan.views.requests.post")
    def test_saves_parent_and_winding_details(
        self, print_post, _atomic, create_entry, detail_filter, create_details
    ):
        create_entry.return_value = FoldingDataModel(
            id=42,
            unitname="Unit A",
            jobno="JOB-1",
            topbottom_des="Top",
            fabclr="Navy",
            folding_part="Body",
            lotno="LOT-1",
            size="M",
        )
        detail_filter.return_value.order_by.return_value.values.return_value = [
            {
                "id": 73,
                "roll_no": "ROLL-1",
                "wgt_kg": Decimal("1.2990"),
                "current_mtr": Decimal("5.0000"),
            }
        ]
        detail_filter.return_value.update.return_value = 1
        request = RequestFactory().post(
            "/api/winding/save/",
            data=json.dumps(self.payload),
            content_type="application/json",
        )

        response = save_winding_entry(request)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            json.loads(response.content),
            {
                "success": True,
                "id": 42,
                "detailCount": 1,
                "printedCount": 1,
                "printErrors": [],
            },
        )
        print_post.assert_called_once_with(
            "http://127.0.0.1:5000/api/fold/print",
            json={
                "unit_name": "Unit A",
                "job_no": "JOB-1",
                "tb_name": "Top",
                "fab_color": "Navy",
                "part": "Body",
                "lot_no": "LOT-1",
                "size": "M",
                "wgt_kg": "1.2990",
                "mtrs": "5.0000",
                "id": "73",
                "roll_no": "ROLL-1",
            },
            timeout=10,
        )
        detail_filter.return_value.update.assert_called_once_with(sticker=True)
        self.assertEqual(create_entry.call_args.kwargs["emp_id"], "EMP-1")
        self.assertEqual(create_entry.call_args.kwargs["current_kg"], Decimal("1.2990"))
        detail = create_details.call_args.args[0][0]
        self.assertEqual(detail.wgt_kg, Decimal("1.2990"))
        self.assertEqual(detail.roll_no, "ROLL-1")
        self.assertEqual(detail.w_id, 2)


class WindingSummaryTests(SimpleTestCase):
    @patch("production_live_scan.views.folding_data.objects.filter")
    @patch("production_live_scan.views.ViewFabricfoldingRibdetails.objects.using")
    def test_summary_includes_saved_previous_winding_totals(
        self,
        source_using,
        saved_filter,
    ):
        source_using.return_value.filter.return_value.values.return_value.order_by.return_value = [
            {
                "comboclr": "Navy",
                "portion_des": "Body",
                "fabclr": "Navy",
                "lotno": "LOT-1",
                "siz": "M",
                "kg": Decimal("2.0000"),
                "mtr": Decimal("10.0000"),
            }
        ]
        saved_filter.return_value.values.return_value.annotate.return_value = [
            {
                "color": "Navy",
                "folding_part": "Body",
                "fabclr": "Navy",
                "lotno": "LOT-1",
                "size": "M",
                "previous_kg": Decimal("1.2990"),
                "previous_mtr": Decimal("5.0000"),
            }
        ]
        request = RequestFactory().get(
            "/api/winding/summary/",
            {"unit": "Unit A", "jobno": "JOB-1", "topbottom": "Top"},
        )

        response = get_winding_summary_details(request)

        row = json.loads(response.content)["rows"][0]
        self.assertEqual(row["prevKg"], "1.2990")
        self.assertEqual(row["prevMtr"], "5.0000")


class WindingCuttingSizeTests(SimpleTestCase):
    @patch("production_live_scan.views.Rope_cutting_data.objects.filter")
    @patch("production_live_scan.views.ViewCuttingQtyDetailsLotUnit.objects.using")
    def test_sizes_include_saved_previous_cut_totals(
        self,
        source_using,
        previous_filter,
    ):
        source_using.return_value.filter.return_value.values.return_value.order_by.return_value = [
            {"name": "M", "noofpcs": 12},
            {"name": "L", "noofpcs": 8},
        ]
        (
            previous_filter.return_value.exclude.return_value.exclude.return_value
            .values.return_value.annotate.return_value
        ) = [{"size": "m", "prev_cut": 4}]
        request = RequestFactory().get(
            "/api/winding/sizes/",
            {
                "unit": "Unit A",
                "job_no": "JOB-1",
                "top_bottom": "Top",
                "colour_combo": "Navy",
                "folding_parts": "Body",
                "lot_no": "LOT-1",
            },
        )

        response = get_winding_cutting_sizes(request)

        source_using.return_value.filter.assert_called_once_with(
            unitname__iexact="Unit A",
            jobno__iexact="JOB-1",
            topbottom_des__iexact="Top",
            comboclr__iexact="Navy",
            lotno__iexact="LOT-1",
        )
        previous_filter.assert_called_once_with(
            unitname__iexact="Unit A",
            jobno__iexact="JOB-1",
            topbottom__iexact="Top",
            color__iexact="Navy",
            folding_part__iexact="Body",
            lotno__iexact="LOT-1",
        )
        self.assertEqual(
            json.loads(response.content)["sizes"],
            [
                {"size": "M", "cut_qty": 12, "prev_cut": 4},
                {"size": "L", "cut_qty": 8, "prev_cut": 0},
            ],
        )

    @patch("production_live_scan.views.ViewFabricfoldingRibdetails.objects.using")
    def test_colours_use_selected_unit_job_and_topbottom(self, source_using):
        (
            source_using.return_value.filter.return_value
            .exclude.return_value.exclude.return_value
            .values_list.return_value.distinct.return_value.order_by.return_value
        ) = ["Navy"]
        request = RequestFactory().get(
            "/api/winding/colours/",
            {
                "unit": "Unit A",
                "job_no": "JOB-1",
                "top_bottom": "Top",
            },
        )

        response = get_winding_colours(request)

        source_using.return_value.filter.assert_called_once_with(
            unitname__iexact="Unit A",
            jobno__iexact="JOB-1",
            topbottom_des__iexact="Top",
        )
        self.assertEqual(json.loads(response.content)["colours"], ["Navy"])


class RopeCuttingAvailableRollTests(SimpleTestCase):
    @patch("production_live_scan.views.folding_data_details.objects.filter")
    @patch("production_live_scan.views.folding_data.objects.filter")
    def test_rolls_are_loaded_through_matching_folding_entry_ids(
        self,
        folding_filter,
        details_filter,
    ):
        folding_filter.return_value.values_list.return_value = [17]
        details_filter.return_value.values.return_value.order_by.return_value = [
            {
                "id": 29,
                "roll_no": "ROLL-1",
                "color": "Navy",
                "lotno": "LOT-1",
                "fabric": "Rib",
                "kgs": Decimal("1.2500"),
                "mtr": Decimal("8.5000"),
            }
        ]
        request = RequestFactory().get(
            "/api/winding/folding-rolls/",
            {
                "unit": "Unit A",
                "job_no": "JOB-1",
                "top_bottom": "Top",
                "colour_combo": "Navy",
                "folding_parts": "Body",
                "lot_no": "LOT-1",
                "size": "M",
            },
        )

        response = get_rope_cutting_available_rolls(request)

        folding_filter.assert_called_once_with(
            topbottom_des__iexact="Top",
            jobno__iexact="JOB-1",
            unitname__iexact="Unit A",
            color__iexact="Navy",
            folding_part__iexact="Body",
            lotno__iexact="LOT-1",
            size__iexact="M",
        )
        details_filter.assert_called_once_with(
            folding_data_id__in=[17],
            rope_cutting__isnull=True,
        )
        self.assertEqual(
            json.loads(response.content)["rolls"],
            [
                {
                    "detailId": 29,
                    "rollNo": "ROLL-1",
                    "colour": "Navy",
                    "lotNo": "LOT-1",
                    "fabric": "Rib",
                    "siz": "M",
                    "kgs": 1.25,
                    "mtrs": 8.5,
                }
            ],
        )


class SaveRopeCuttingEntryTests(SimpleTestCase):
    def setUp(self):
        self.payload = {
            "date": "2026-11-23",
            "unit": "Unit A",
            "jobNo": "JOB-1",
            "process": "Elastic",
            "topBott": "Top",
            "colourCombo": "Navy",
            "foldingParts": "Body",
            "lotNo": "LOT-1",
            "size": "M",
            "cuttingQty": 12,
            "currentQty": 6,
            "detailIds": [9],
            "bundles": [{"qty": 2}, {"qty": 4}],
        }

    def test_saves_cutting_header_bundles_and_links_fold_details(self):
        request = RequestFactory().post(
            "/api/winding/rope-cutting/save/",
            data=json.dumps(self.payload),
            content_type="application/json",
        )
        selected_query = MagicMock()
        selected_query.values.return_value = [
            {
                "id": 9,
                "kgs": Decimal("3.6000"),
                "mtr": Decimal("0.0000"),
            }
        ]
        link_query = MagicMock()
        link_query.update.return_value = 1
        bundle_query = MagicMock()
        bundle_query.order_by.return_value.values.return_value = [
            {"id": 61, "bundle_qty": 2},
            {"id": 62, "bundle_qty": 4},
        ]
        sticker_update_query = MagicMock()
        sticker_update_query.update.return_value = 1

        with (
            patch("production_live_scan.views.Rope_cutting_data.objects.create") as header_create,
            patch(
                "production_live_scan.views.Rope_cutting_data_details.objects.bulk_create"
            ) as details_create,
            patch(
                "production_live_scan.views.Rope_cutting_data_details.objects.filter",
                side_effect=[bundle_query, sticker_update_query, sticker_update_query],
            ) as bundle_details_filter,
            patch(
                "production_live_scan.views.folding_data_details.objects.filter",
                side_effect=[selected_query, link_query],
            ) as fold_details_filter,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
            patch("production_live_scan.views.requests.post") as print_post,
        ):
            header_create.return_value = RopeCuttingDataModel(
                id=42,
                unitname="Unit A",
                jobno="JOB-1",
                topbottom="Top",
                color="Navy",
                folding_part="Body",
                lotno="LOT-1",
                size="M",
            )
            response = save_rope_cutting_entry(request)

        self.assertEqual(response.status_code, 201, json.loads(response.content))
        self.assertEqual(
            json.loads(response.content),
            {
                "success": True,
                "id": 42,
                "detailCount": 2,
                "rollCount": 1,
                "printedCount": 2,
                "printErrors": [],
            },
        )
        self.assertEqual(
            [call.kwargs["json"] for call in print_post.call_args_list],
            [
                {
                    "unitname": "Unit A",
                    "jobno": "JOB-1",
                    "topbottom": "Top",
                    "color": "Navy",
                    "folding_part": "Body",
                    "lotno": "LOT-1",
                    "size": "M",
                    "bundle_qty": "2",
                    "id": "61",
                },
                {
                    "unitname": "Unit A",
                    "jobno": "JOB-1",
                    "topbottom": "Top",
                    "color": "Navy",
                    "folding_part": "Body",
                    "lotno": "LOT-1",
                    "size": "M",
                    "bundle_qty": "4",
                    "id": "62",
                },
            ],
        )
        self.assertEqual(print_post.call_count, 2)
        self.assertTrue(
            all(
                call.args[0] == "http://127.0.0.1:5000/api/fold/cutting/print"
                and call.kwargs["timeout"] == 10
                for call in print_post.call_args_list
            )
        )
        self.assertEqual(sticker_update_query.update.call_count, 2)
        self.assertTrue(
            all(
                call.kwargs == {"sticker": True}
                for call in sticker_update_query.update.call_args_list
            )
        )
        header_values = header_create.call_args.kwargs
        self.assertEqual(
            {key: value for key, value in header_values.items() if key != "date"},
            {
                "jobno": "JOB-1",
                "topbottom": "Top",
                "unitname": "Unit A",
                "color": "Navy",
                "folding_part": "Body",
                "lotno": "LOT-1",
                "size": "M",
                "process": "Elastic",
                "cutting_qty": "12",
                "current_qty": "6",
                "total_roll": 1,
                "kgs": "3.6000",
                "mtrs": "0",
            },
        )
        saved_bundles = details_create.call_args.args[0]
        self.assertEqual(
            [(row.bundle_qty, row.s_no) for row in saved_bundles],
            [(2, 1), (4, 2)],
        )
        fold_details_filter.assert_called_with(
            id__in=[9],
            rope_cutting__isnull=True,
        )
        link_query.update.assert_called_once_with(rope_cutting=42)

    def test_requires_process_selection(self):
        self.payload.pop("process")
        request = RequestFactory().post(
            "/api/winding/rope-cutting/save/",
            data=json.dumps(self.payload),
            content_type="application/json",
        )

        with patch("production_live_scan.views.Rope_cutting_data.objects.create") as header_create:
            response = save_rope_cutting_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(json.loads(response.content)["error"], "Process is required.")
        header_create.assert_not_called()

    def test_rejects_bundle_quantities_that_do_not_match_current_qty(self):
        self.payload["bundles"] = [{"qty": 5}]
        request = RequestFactory().post(
            "/api/winding/rope-cutting/save/",
            data=json.dumps(self.payload),
            content_type="application/json",
        )

        with (
            patch("production_live_scan.views.Rope_cutting_data.objects.create") as header_create,
            patch(
                "production_live_scan.views.Rope_cutting_data_details.objects.bulk_create"
            ) as details_create,
        ):
            response = save_rope_cutting_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("must total 6 pcs", json.loads(response.content)["error"])
        header_create.assert_not_called()
        details_create.assert_not_called()


class AssemblyTransferFilteringTests(SimpleTestCase):
    def test_bundle_listing_includes_destination_transfer_bundles(self):
        request = APIRequestFactory().get(
            "/get_input_scan_bundles/",
            {
                "unit": "1",
                "line": "2",
                "job_no": "J7123A",
                "process_des": "Current process",
                "top_bottom": "Shorts",
            },
        )
        input_result = {
            "bundle_id": "input-bundle",
            "mbud": "input-mbud",
            "job_no": "J7123A",
            "color": "Black",
            "bdl_no": "1",
            "size": "M",
            "tb_name": "Shorts",
            "pc": "1",
            "entry_date": None,
        }
        transferred_result = {
            "bundle_id": "transferred-bundle",
            "mbud": "transfer-mbud",
            "job_no": "J7123A",
            "color": "Black",
            "bdl_no": "2",
            "size": "M",
            "tb_name": "Shorts",
            "pc": "1",
            "entry_date": None,
        }
        input_queryset = MagicMock()
        input_queryset.values.return_value = [input_result]
        transfer_queryset = MagicMock()
        transfer_queryset.values.return_value = [transferred_result]

        with (
            patch("production_live_scan.views.unit_input.objects.filter") as input_filter,
            patch(
                "production_live_scan.views.get_eligible_assembly_bundle_ids_for_processes",
                return_value=(True, None, None),
            ),
            patch(
                "production_live_scan.views.get_assembly_dependency_statuses",
                return_value=[{"process": "Current process", "verified": True}],
            ),
            patch(
                "production_live_scan.views.get_and_preparatory_processes",
                return_value=[],
            ),
            patch("production_live_scan.views.get_transfer_unit_and_line", return_value=(11, 22)),
            patch(
                "production_live_scan.views.get_already_assembled_bundle_ids",
                return_value=set(),
            ),
            patch("production_live_scan.views.bundle_transfer.objects.filter") as transfer_filter,
        ):
            input_filter.return_value.order_by.return_value.filter.return_value.filter.return_value.exclude.return_value = (
                input_queryset
            )
            transfer_filter.return_value.filter.return_value.exclude.return_value = (
                transfer_queryset
            )
            response = GetUnitDataAPIView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        transfer_filter.assert_any_call(
            unit=11,
            line=22,
            job_no__iexact="J7123A",
        )
        self.assertEqual(
            [row['bundle_id'] for row in response.data['data']],
            ["input-bundle", "transferred-bundle"],
        )
        self.assertEqual(
            response.data["dependency_statuses"],
            [{"process": "Current process", "verified": True}],
        )

    @patch("production_live_scan.views.Assembly_data.objects.filter")
    @patch("production_live_scan.views.dependency.objects.filter")
    @patch("production_live_scan.views.bundle_transfer.objects.filter")
    @patch("production_live_scan.views.get_transfer_unit_and_line", return_value=(11, None))
    def test_transferred_sequence_is_used_for_dependency_eligibility(
        self,
        transfer_location,
        transfer_filter,
        dependency_filter,
        assembly_filter,
    ):
        process_dependency = SimpleNamespace(
            verify=True,
            and_or=True,
            or_only=False,
            data_entries=MagicMock(),
        )
        process_dependency.data_entries.values_list.return_value = [
            ("Previous process", True, False),
            ("Transferred process", False, True),
        ]
        dependency_filter.return_value.filter.return_value.order_by.return_value.first.return_value = (
            process_dependency
        )
        completed_query = MagicMock()
        assembly_filter.return_value = completed_query
        completed_query.filter.return_value.filter.return_value.values_list.return_value = [
            ("bundle-1", "Previous process")
        ]
        transfer_query = MagicMock()
        transfer_filter.return_value = transfer_query
        transfer_query.filter.return_value.filter.return_value.values_list.return_value = [
            ("bundle-1", "Transferred process")
        ]

        result = get_eligible_assembly_bundle_ids(
            "J7123A",
            "Current process",
            "Shorts",
            "1",
        )

        self.assertEqual(result, (True, {"bundle-1"}, None))
        assembly_filter.assert_called_once_with(
            job_no__iexact="J7123A",
            unit_transfer=False,
        )
        completed_query.filter.assert_any_call(unit="1")
        completed_query.filter.return_value.filter.assert_called_once_with(
            tb_name__iexact="Shorts"
        )
        transfer_filter.assert_called_once_with(job_no__iexact="J7123A")
        transfer_query.filter.assert_any_call(unit=11)

    @patch("production_live_scan.views.Assembly_data.objects.filter")
    @patch("production_live_scan.views.bundle_transfer.objects.filter")
    @patch("production_live_scan.views.get_transfer_unit_and_line", return_value=(11, None))
    def test_same_sequence_validation_reads_both_tables(
        self,
        transfer_location,
        transfer_filter,
        assembly_filter,
    ):
        assembly_rows = assembly_filter.return_value
        assembly_rows.filter.return_value.values_list.return_value = ["assembly-bundle"]
        transferred_rows = transfer_filter.return_value
        transferred_rows.filter.return_value.values_list.return_value = ["transfer-bundle"]

        bundle_ids = get_already_assembled_bundle_ids(
            "J7123A",
            "1",
            "Current process",
        )

        self.assertEqual(bundle_ids, {"assembly-bundle", "transfer-bundle"})
        assembly_filter.assert_called_once_with(
            job_no__iexact="J7123A",
            unit="1",
            unit_transfer=False,
        )
        transfer_filter.assert_called_once_with(
            job_no__iexact="J7123A",
            unit=11,
        )


class BundleLastProcessTests(TestCase):
    @patch("production_live_scan.views.Assembly_data.objects.filter")
    def test_returns_latest_saved_process(self, filter_bundles):
        filter_bundles.return_value.order_by.return_value.values.return_value.first.return_value = {
            "seq": "Shorts FrontRise Attach",
            "job_no": "J7123A",
            "tb_name": "Shorts",
        }
        request = APIRequestFactory().get(
            "/bundle-last-process/",
            {"bundle_id": "1~99683~"},
        )

        response = get_bundle_last_process(request)

        self.assertEqual(
            response.data,
            {
                "available": True,
                "last_process": "Shorts FrontRise Attach",
                "job_no": "J7123A",
                "top_bottom": "Shorts",
            },
        )
        filter_bundles.assert_called_once_with(bundle_id__iexact="1~99683~")

    @patch("production_live_scan.views.Assembly_data.objects.filter")
    def test_returns_unavailable_when_no_saved_process_exists(self, filter_bundles):
        filter_bundles.return_value.order_by.return_value.values.return_value.first.return_value = None
        request = APIRequestFactory().get(
            "/bundle-last-process/",
            {"bundle_id": "1~99683~"},
        )

        response = get_bundle_last_process(request)

        self.assertEqual(
            response.data,
            {"available": False, "message": "Bundle not available"},
        )


class SaveAssemblySelectionTests(SimpleTestCase):
    def test_save_copies_selected_bundles_and_marks_only_unit_transfer(self):
        request = APIRequestFactory().post(
            "/api/assembly/save/",
            {
                "selected_ids": [12],
                "unit_id": 3,
                "line_id": 8,
            },
            format="json",
        )
        bundle = SimpleNamespace(
            id=12,
            job_no="J7123A",
            tb_id=4,
            tb_name="Shorts",
            machine="M-1",
            seq="Side seam",
            bundle_id="bundle-12",
            bdl_no="12",
            mbud="mbud",
            size="M",
            size_id=5,
            color="Black",
            pc="1",
            lot="lot-1",
            emp_id="EMP123",
        )
        bundles = MagicMock()
        bundles.count.return_value = 1
        bundles.__iter__.return_value = iter([bundle])
        transfer_time = datetime(2026, 10, 7, 10, 30, tzinfo=datetime_timezone.utc)

        with (
            patch("production_live_scan.views.Unit.objects.filter") as unit_filter,
            patch("production_live_scan.views.Line.objects.filter") as line_filter,
            patch(
                "production_live_scan.views.Assembly_data.objects.select_for_update"
            ) as select_for_update,
            patch("production_live_scan.views.Assembly_data.objects.filter") as assembly_filter,
            patch("production_live_scan.views.bundle_transfer.objects.bulk_create") as bulk_create,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
            patch("production_live_scan.views.timezone.now", return_value=transfer_time),
        ):
            unit_filter.return_value.exists.return_value = True
            line_filter.return_value.exists.return_value = True
            select_for_update.return_value.filter.return_value = bundles
            assembly_filter.return_value.update.return_value = 1

            response = SaveAssemblySelectionView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        transferred = bulk_create.call_args.args[0][0]
        self.assertEqual(transferred.unit, 3)
        self.assertEqual(transferred.line, 8)
        self.assertEqual(transferred.bundle_id, "bundle-12")
        self.assertEqual(transferred.date, transfer_time)
        self.assertEqual(transferred.entry_date, transfer_time)
        self.assertEqual(transferred.emp_id, "EMP123")
        assembly_filter.return_value.update.assert_called_once_with(unit_transfer=True)


class DependencyVerificationTests(SimpleTestCase):
    def test_verification_saves_logged_in_username_and_timestamp(self):
        verifier = SimpleNamespace(
            pk=42,
            username="line-supervisor",
            is_authenticated=True,
            get_username=lambda: "line-supervisor",
        )
        dependencies = MagicMock()
        dependencies.exists.return_value = True
        dependencies.update.return_value = 2
        verified_at = datetime(2026, 10, 6, tzinfo=datetime_timezone.utc)
        request = APIRequestFactory().post(
            "/verify_process_dependency/",
            data=json.dumps({
                "username": "admin",
                "password": "admin",
                "job_no": "J7123A",
                "tb_id": 3,
            }),
            content_type="application/json",
        )
        force_authenticate(request, user=verifier)

        with (
            patch(
                "production_live_scan.views.dependency.objects.select_for_update"
            ) as select_for_update,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
            patch("production_live_scan.views.timezone.now", return_value=verified_at),
        ):
            select_for_update.return_value.filter.return_value = dependencies
            response = verify_process_dependency(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            json.loads(response.content)["verify_user"],
            "line-supervisor",
        )
        dependencies.update.assert_called_once_with(
            verify=True,
            verify_user="line-supervisor",
            verify_date=verified_at,
        )

    def test_verification_requires_admin_popup_credentials(self):
        verifier = SimpleNamespace(pk=17, is_authenticated=True)
        request = APIRequestFactory().post(
            "/verify_process_dependency/",
            data=json.dumps({
                "username": "operator",
                "password": "password",
                "job_no": "J7123A",
                "tb_id": 3,
            }),
            content_type="application/json",
        )
        force_authenticate(request, user=verifier)

        response = verify_process_dependency(request)

        self.assertEqual(response.status_code, 403)


class DependencyMutationPasswordTests(SimpleTestCase):
    def test_save_persists_include_wgt(self):
        request = RequestFactory().post(
            "/save_process_dependency/",
            data=json.dumps({
                "password": "12345",
                "dependencies": [{
                    "job_no": "J7123A",
                    "tb_id": 3,
                    "process_id": 7,
                    "include_wgt": True,
                    "kgs_part": "Body",
                }],
            }),
            content_type="application/json",
        )
        existing_group = MagicMock()
        existing_group.filter.return_value.exists.return_value = False
        existing_group.exists.return_value = False
        dependency_row = MagicMock()

        with (
            patch("production_live_scan.views.dependency") as dependency_model,
            patch("production_live_scan.views.dependency_data"),
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            dependency_model.objects.select_for_update.return_value.filter.return_value = existing_group
            dependency_model.objects.filter.return_value.order_by.return_value.first.return_value = None
            dependency_model.return_value = dependency_row

            response = save_process_dependency(request)

        self.assertEqual(response.status_code, 201)
        self.assertTrue(dependency_row.include_wgt)
        self.assertEqual(dependency_row.kgs_part, "Body")
        dependency_row.save.assert_called_once()

    def test_save_accepts_action_password(self):
        request = RequestFactory().post(
            "/save_process_dependency/",
            data=json.dumps({"password": "12345", "dependencies": []}),
            content_type="application/json",
        )
        existing_group = MagicMock()
        existing_group.filter.return_value.exists.return_value = False
        existing_group.exists.return_value = False

        with (
            patch(
                "production_live_scan.views.dependency.objects.select_for_update"
            ) as select_for_update,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            select_for_update.return_value.filter.return_value = existing_group
            response = save_process_dependency(request)

        self.assertEqual(response.status_code, 201)

    def test_save_requires_action_password(self):
        request = RequestFactory().post(
            "/save_process_dependency/",
            data=json.dumps({"password": "wrong", "dependencies": []}),
            content_type="application/json",
        )

        with patch("production_live_scan.views.dependency.objects") as dependency_objects:
            response = save_process_dependency(request)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(json.loads(response.content)["error"], "Invalid password")
        dependency_objects.select_for_update.assert_not_called()

    def test_delete_accepts_action_password(self):
        request = RequestFactory().post(
            "/delete_process_dependency/",
            data=json.dumps({
                "password": "12345",
                "job_no": "J7123A",
                "tb_id": 3,
            }),
            content_type="application/json",
        )
        dependencies = MagicMock()
        dependencies.exists.return_value = True
        dependencies.delete.return_value = (1, {"production_live_scan.dependency": 1})

        with (
            patch(
                "production_live_scan.views.dependency.objects.select_for_update"
            ) as select_for_update,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            select_for_update.return_value.filter.return_value = dependencies
            response = delete_process_dependency(request)

        self.assertEqual(response.status_code, 200)
        dependencies.delete.assert_called_once()

    def test_delete_requires_action_password(self):
        request = RequestFactory().post(
            "/delete_process_dependency/",
            data=json.dumps({
                "password": "",
                "job_no": "J7123A",
                "tb_id": 3,
            }),
            content_type="application/json",
        )

        with patch("production_live_scan.views.dependency.objects") as dependency_objects:
            response = delete_process_dependency(request)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(json.loads(response.content)["error"], "Invalid password")
        dependency_objects.select_for_update.assert_not_called()


class UserUnitPermissionTests(SimpleTestCase):
    def test_machine_transfer_permissions_are_saved(self):
        request = RequestFactory().post(
            "/user-unit-permission/",
            data=json.dumps({
                "user_id": 7,
                "app": "machine_transfer",
                "unit_ids": [1, 2],
            }),
            content_type="application/json",
        )

        with (
            patch("production_live_scan.views.User.objects.filter") as users,
            patch("production_live_scan.views.Unit.objects.filter") as units,
            patch(
                "production_live_scan.views.user_unit_permission.objects.filter"
            ) as existing_permissions,
            patch(
                "production_live_scan.views.user_unit_permission.objects.bulk_create"
            ) as bulk_create,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            users.return_value.first.return_value = SimpleNamespace(id=7)
            units.return_value.values_list.return_value = [1, 2]

            response = UserUnitPermissionView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content)["app"], "machine_transfer")
        self.assertEqual(json.loads(response.content)["unit_ids"], [1, 2])
        self.assertTrue(all(
            permission.app == "machine_transfer"
            for permission in bulk_create.call_args.args[0]
        ))
        existing_permissions.assert_called_once_with(user_id=7, app="machine_transfer")


class ElasticConsumptionTests(SimpleTestCase):
    def test_size_details_prefers_saved_consumption(self):
        order_query = MagicMock()
        order_query.values.return_value.annotate.return_value.order_by.return_value = [
            {"siz": "M", "qty": 10}
        ]
        saved_query = MagicMock()
        saved_query.order_by.return_value.filter.return_value.first.return_value = (
            SimpleNamespace(cons=Decimal("3.25"))
        )
        cutting_query = MagicMock()
        cutting_query.order_by.return_value.first.return_value = None

        request = APIRequestFactory().get(
            "/elastic/sizes/",
            {
                "ordno": "ORD-1",
                "jobno": "ORD-1",
                "topbottom": "TOP",
                "colour": "BLACK",
            },
        )
        with (
            patch("production_live_scan.views.ViewOrdersummary") as orders,
            patch("production_live_scan.views.elastic_cons") as saved,
            patch("production_live_scan.views.ViewElasticCons") as source,
            patch("production_live_scan.views.ViewCuttingQtyDetails") as cutting,
        ):
            orders.objects.using.return_value.filter.return_value = order_query
            saved.objects.filter.return_value = saved_query
            cutting.objects.using.return_value.filter.return_value = cutting_query

            response = elastic_size_details(request)

        self.assertEqual(response.data[0]["len_cms"], "3.25")
        self.assertEqual(response.data[0]["cons_source"], "elastic_cons")
        source.objects.using.assert_not_called()

    def test_size_details_falls_back_to_view_when_no_saved_value(self):
        order_query = MagicMock()
        order_query.values.return_value.annotate.return_value.order_by.return_value = [
            {"siz": "M", "qty": 10}
        ]
        saved_query = MagicMock()
        saved_ordered_query = saved_query.order_by.return_value
        saved_ordered_query.filter.return_value.first.return_value = None
        saved_ordered_query.first.return_value = None
        source_query = MagicMock()
        source_query.order_by.return_value.first.return_value = (
            SimpleNamespace(cons=Decimal("2.50"))
        )
        cutting_query = MagicMock()
        cutting_query.order_by.return_value.first.return_value = None

        request = APIRequestFactory().get(
            "/elastic/sizes/",
            {"ordno": "ORD-1", "topbottom": "TOP", "colour": "BLACK"},
        )
        with (
            patch("production_live_scan.views.ViewOrdersummary") as orders,
            patch("production_live_scan.views.elastic_cons") as saved,
            patch("production_live_scan.views.ViewElasticCons") as source,
            patch("production_live_scan.views.ViewCuttingQtyDetails") as cutting,
        ):
            orders.objects.using.return_value.filter.return_value = order_query
            saved.objects.filter.return_value = saved_query
            source.objects.using.return_value.filter.return_value = source_query
            cutting.objects.using.return_value.filter.return_value = cutting_query

            response = elastic_size_details(request)

        self.assertEqual(response.data[0]["len_cms"], "2.50")
        self.assertEqual(response.data[0]["cons_source"], "view_elastic_cons")
        source.objects.using.assert_called_once_with("demo")

    def test_save_creates_values_for_unset_sizes(self):
        request = APIRequestFactory().post(
            "/elastic/cons/save/",
            {
                "jobno": "ORD-1",
                "topbottom": "TOP",
                "colour": "BLACK",
                "sizes": [
                    {"size": "M", "len_cms": "3.25"},
                    {"size": "L", "len_cms": "3.50"},
                ],
            },
            format="json",
        )
        with (
            patch("production_live_scan.views.elastic_cons") as saved,
            patch(
                "production_live_scan.views.transaction.atomic",
                return_value=nullcontext(),
            ),
        ):
            saved._meta = ElasticConsModel._meta
            matching_rows = saved.objects.filter.return_value
            matching_rows.exists.return_value = False

            response = save_elastic_cons(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["saved_count"], 2)
        self.assertEqual(response.data["saved_sizes"], ["M", "L"])
        self.assertEqual(saved.objects.create.call_count, 2)
        self.assertEqual(
            saved.objects.create.call_args_list[0].kwargs,
            {
                "jobno": "ORD-1",
                "sizedescr": "M",
                "cons": Decimal("3.25"),
                "topbott": "TOP",
                "color": "BLACK",
            },
        )

    def test_save_updates_existing_values(self):
        request = APIRequestFactory().post(
            "/elastic/cons/save/",
            {
                "jobno": "ORD-1",
                "topbottom": "TOP",
                "colour": "BLACK",
                "sizes": [{"size": "M", "len_cms": "3.25"}],
            },
            format="json",
        )
        with (
            patch("production_live_scan.views.elastic_cons") as saved,
            patch(
                "production_live_scan.views.transaction.atomic",
                return_value=nullcontext(),
            ),
        ):
            saved._meta = ElasticConsModel._meta
            saved.objects.filter.return_value.exists.return_value = True

            response = save_elastic_cons(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["saved_count"], 1)
        saved.objects.filter.return_value.update.assert_called_once_with(cons=Decimal("3.25"))
        saved.objects.create.assert_not_called()


class ElasticCuttingEntrySaveTests(SimpleTestCase):
    def setUp(self):
        self.payload = {
            "date": "2026-11-17",
            "order_no": "ORD-1",
            "topbottom": "TOP",
            "color": "BLACK",
            "elastic_description": "Waist Elastic",
            "inward_mtrs": "100",
            "actual_consumption": "0.20",
            "wastage": "0.13",
            "sizes": [{
                "size": "M",
                "len_cm": "3.25",
                "order_qty": "20",
                "pcs_cut": "15",
                "prev_cut_qty": "",
                "elastic_cutting_qty": "10",
                "bundles": [
                    {"bdl_no": 1, "bdl_qty": 4},
                    {"bdl_no": 2, "bdl_qty": 6},
                ],
            }, {
                "size": "L",
                "len_cm": "2",
                "order_qty": "15",
                "pcs_cut": "10",
                "prev_cut_qty": "",
                "elastic_cutting_qty": "",
                "bundles": [],
            }],
        }

    def test_saves_header_and_one_detail_per_bundle(self):
        request = APIRequestFactory().post(
            "/elastic/save/", self.payload, format="json"
        )
        with (
            patch("production_live_scan.views.Elastic_cutting_qty.objects.create") as header_create,
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.bulk_create") as details_create,
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.filter") as details_filter,
            patch("production_live_scan.views.elastic_cut_sticker.objects.all") as stickers_all,
            patch("production_live_scan.views.elastic_cut_sticker.objects.bulk_create") as stickers_create,
            patch("production_live_scan.views.elastic_cut_sticker.objects.filter") as stickers_filter,
            patch("production_live_scan.views.requests.post") as print_post,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            details_filter.return_value.order_by.return_value = [
                    SimpleNamespace(bdl_id=101, size="M", bdl_qty="4", elastic_cutting_qty="4"),
                    SimpleNamespace(bdl_id=102, size="M", bdl_qty="6", elastic_cutting_qty="6"),
                ]
            header_create.return_value = ElasticCuttingQtyModel(entry_no=42)
            print_post.return_value.raise_for_status.return_value = None
            response = save_elastic_cutting_entry(request)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["entry_no"], 42)
        self.assertEqual(response.data["printed_count"], 2)
        self.assertEqual(header_create.call_args.kwargs["total_cutting_qty"], "10")
        self.assertEqual(header_create.call_args.kwargs["estimate_mtrs"], "0.33")
        saved_details = details_create.call_args.args[0]
        self.assertEqual(len(saved_details), 2)
        self.assertEqual(
            [(row.bdl_no, row.bdl_qty, row.elastic_cutting_qty) for row in saved_details],
            [("1", "4", "4"), ("2", "6", "6")],
        )
        stickers_all.return_value.delete.assert_called_once_with()
        self.assertEqual(
            [
                (row.job_no, row.topbottom, row.color, row.size, row.dc_id, row.pcs)
                for row in stickers_create.call_args.args[0]
            ],
            [
                ("ORD-1", "TOP", "BLACK", "M", "101", 4),
                ("ORD-1", "TOP", "BLACK", "M", "102", 6),
            ],
        )
        print_post.assert_any_call(
            "http://10.1.21.154:5000/api/print",
            json={
                "job_no": "ORD-1",
                "tb_name": "TOP",
                "color": "BLACK",
                "size": "M",
                "id": "101",
                "pcs": "4",
            },
            timeout=15,
        )
        self.assertEqual(
            [call.kwargs for call in stickers_filter.call_args_list],
            [{"dc_id": "101"}, {"dc_id": "102"}],
        )
        self.assertTrue(all(
            call.kwargs == {"print_status": True}
            for call in stickers_filter.return_value.update.call_args_list
        ))

    def test_keeps_print_status_false_when_print_api_fails(self):
        request = APIRequestFactory().post(
            "/elastic/save/", self.payload, format="json"
        )
        with (
            patch("production_live_scan.views.Elastic_cutting_qty.objects.create") as header_create,
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.bulk_create"),
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.filter") as details_filter,
            patch("production_live_scan.views.elastic_cut_sticker.objects.all"),
            patch("production_live_scan.views.elastic_cut_sticker.objects.bulk_create"),
            patch("production_live_scan.views.elastic_cut_sticker.objects.filter") as stickers_filter,
            patch(
                "production_live_scan.views.requests.post",
                side_effect=requests.exceptions.ConnectionError("printer offline"),
            ),
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            details_filter.return_value.order_by.return_value = [
                SimpleNamespace(bdl_id=104, size="M", bdl_qty="10", elastic_cutting_qty="10"),
            ]
            header_create.return_value = ElasticCuttingQtyModel(entry_no=44)
            response = save_elastic_cutting_entry(request)

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["entry_no"], 44)
        self.assertIn("printer offline", response.data["print_error"])
        stickers_filter.return_value.update.assert_not_called()

    def test_rejects_bundle_total_that_differs_from_current_cut_qty(self):
        self.payload["sizes"][0]["bundles"] = [{"bdl_no": 1, "bdl_qty": 9}]
        request = APIRequestFactory().post(
            "/elastic/save/", self.payload, format="json"
        )
        with (
            patch("production_live_scan.views.Elastic_cutting_qty.objects.create") as header_create,
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.bulk_create") as details_create,
        ):
            response = save_elastic_cutting_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("must total 10 pcs", response.data["error"])
        header_create.assert_not_called()
        details_create.assert_not_called()

    def test_rejects_save_when_no_current_cut_qty_is_entered(self):
        self.payload["sizes"][0]["elastic_cutting_qty"] = ""
        self.payload["sizes"][0]["bundles"] = []
        request = APIRequestFactory().post(
            "/elastic/save/", self.payload, format="json"
        )
        with (
            patch("production_live_scan.views.Elastic_cutting_qty.objects.create") as header_create,
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.bulk_create") as details_create,
        ):
            response = save_elastic_cutting_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("Elastic Current Cut Qty", response.data["error"])
        header_create.assert_not_called()
        details_create.assert_not_called()

    def test_rejects_elastic_cut_qty_above_order_and_cut_limit(self):
        self.payload["sizes"][0]["elastic_cutting_qty"] = "21"
        self.payload["sizes"][0]["bundles"] = [{"bdl_no": 1, "bdl_qty": 21}]
        request = APIRequestFactory().post(
            "/elastic/save/", self.payload, format="json"
        )
        with patch("production_live_scan.views.Elastic_cutting_qty.objects.create") as header_create:
            response = save_elastic_cutting_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("quantity limit", response.data["error"])
        header_create.assert_not_called()

    def test_rejects_actual_consumption_outside_estimate_tolerance(self):
        self.payload["actual_consumption"] = "10"
        self.payload["wastage"] = "0"
        request = APIRequestFactory().post(
            "/elastic/save/", self.payload, format="json"
        )
        with patch("production_live_scan.views.Elastic_cutting_qty.objects.create") as header_create:
            response = save_elastic_cutting_entry(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("Actual Consumption must be between", response.data["error"])
        header_create.assert_not_called()

    def test_wastage_is_not_part_of_actual_consumption_tolerance(self):
        self.payload["actual_consumption"] = "0.33"
        self.payload["wastage"] = "100"
        request = APIRequestFactory().post(
            "/elastic/save/", self.payload, format="json"
        )
        with (
            patch("production_live_scan.views.Elastic_cutting_qty.objects.create") as header_create,
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.bulk_create"),
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.filter") as details_filter,
            patch("production_live_scan.views.elastic_cut_sticker.objects.all"),
            patch("production_live_scan.views.elastic_cut_sticker.objects.bulk_create"),
            patch("production_live_scan.views.elastic_cut_sticker.objects.filter"),
            patch("production_live_scan.views.requests.post") as print_post,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            details_filter.return_value.order_by.return_value = [
                SimpleNamespace(bdl_id=103, size="M", bdl_qty="10", elastic_cutting_qty="10"),
            ]
            header_create.return_value = ElasticCuttingQtyModel(entry_no=43)
            print_post.return_value.raise_for_status.return_value = None
            response = save_elastic_cutting_entry(request)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(header_create.call_args.kwargs["wastage"], "100")


class ElasticDeliverySaveTests(SimpleTestCase):
    def test_saves_delivery_and_links_scanned_bundle_to_delivery_detail(self):
        request = APIRequestFactory().post(
            "/api/delivery/save/",
            {
                "job_no": "ORD-1",
                "topbottom": "TOP",
                "colour": "BLACK",
                "unit": "UNIT-1",
                "process": "Shorts Elastic Ready",
                "details": [{
                    "size": "M",
                    "unit_ord_qty": 20,
                    "unit_cut_qty": 15,
                    "cur_del_qty": 4,
                    "total_bdl": 1,
                    "bdl_ids": [101],
                }],
            },
            format="json",
        )
        bundle = SimpleNamespace(bdl_id=101, size="M", elastic_cutting_qty="4")
        with (
            patch("production_live_scan.views.ElasticDelivery") as delivery_model,
            patch("production_live_scan.views.ElasticDeliveryDetails") as detail_model,
            patch("production_live_scan.views.Elastic_cutting_qty_details") as bundle_model,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            delivery_model.objects.create.return_value = SimpleNamespace(id=12)
            detail_model.objects.create.return_value = SimpleNamespace(id=34)
            locked_bundles = bundle_model.objects.select_for_update.return_value.filter.return_value
            locked_bundles.__iter__.return_value = iter([bundle])

            response = save_elastic_delivery(request)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["delivery_id"], 12)
        self.assertEqual(response.data["detail_ids"], [34])
        self.assertEqual(
            delivery_model.objects.create.call_args.kwargs["process"],
            "Shorts Elastic Ready",
        )
        self.assertEqual(
            detail_model.objects.create.call_args.kwargs,
            {
                "delivery_id": delivery_model.objects.create.return_value,
                "unit_ord_qty": 20,
                "unit_cut_qty": 15,
                "size": "M",
                "cur_del_qty": 4,
                "total_bdl": 1,
            },
        )
        bundle_model.objects.filter.return_value.update.assert_called_once_with(
            delivery=True,
            delivery_id=34,
        )

    def test_rejects_bundle_that_does_not_match_delivery_size(self):
        request = APIRequestFactory().post(
            "/api/delivery/save/",
            {
                "job_no": "ORD-1",
                "topbottom": "TOP",
                "colour": "BLACK",
                "unit": "UNIT-1",
                "process": "Shorts Elastic Ready",
                "details": [{
                    "size": "M",
                    "unit_ord_qty": 20,
                    "unit_cut_qty": 15,
                    "cur_del_qty": 4,
                    "total_bdl": 1,
                    "bdl_ids": [101],
                }],
            },
            format="json",
        )
        bundle = SimpleNamespace(bdl_id=101, size="L", elastic_cutting_qty="4")
        with (
            patch("production_live_scan.views.ElasticDelivery.objects.create") as delivery_create,
            patch("production_live_scan.views.ElasticDeliveryDetails.objects.create") as detail_create,
            patch("production_live_scan.views.Elastic_cutting_qty_details") as bundle_model,
            patch("production_live_scan.views.transaction.atomic", return_value=nullcontext()),
        ):
            locked_bundles = bundle_model.objects.select_for_update.return_value.filter.return_value
            locked_bundles.__iter__.return_value = iter([bundle])

            response = save_elastic_delivery(request)

        self.assertEqual(response.status_code, 400)
        delivery_create.assert_not_called()
        detail_create.assert_not_called()

    def test_requires_process(self):
        request = APIRequestFactory().post(
            "/api/delivery/save/",
            {
                "job_no": "ORD-1",
                "topbottom": "TOP",
                "colour": "BLACK",
                "unit": "UNIT-1",
                "details": [],
            },
            format="json",
        )

        response = save_elastic_delivery(request)

        self.assertEqual(response.status_code, 400)
        self.assertIn("Process", response.data["error"])


class PortionProcessTests(SimpleTestCase):
    def test_returns_saved_process_as_selected_dropdown_option(self):
        request = APIRequestFactory().post(
            "/portion_process/",
            {"jobno": "ORD-1", "topbottom": "SHORTS"},
            format="json",
        )
        cursor = MagicMock()
        cursor.description = [("Trn",), ("Process_des",)]
        cursor.fetchall.return_value = [("R", "Shorts Elastic Ready")]

        with (
            patch("production_live_scan.views.connections") as connections,
            patch("production_live_scan.views.ElasticDelivery.objects.filter") as delivery_filter,
        ):
            connections.__getitem__.return_value.cursor.return_value.__enter__.return_value = cursor
            delivery_filter.return_value.order_by.return_value.values_list.return_value.first.return_value = (
                "Shorts Rip Ready"
            )

            response = portion_process(request)

        payload = json.loads(response.content)
        self.assertEqual(
            payload["data"],
            ["Shorts Elastic Ready", "Shorts Rip Ready"],
        )
        self.assertEqual(payload["selected_process"], "Shorts Rip Ready")


class ElasticDeliveryPrintTests(SimpleTestCase):
    def test_returns_matching_delivery_headers_and_bundle_details(self):
        request = APIRequestFactory().get(
            "/api/delivery/print/",
            {
                "job_no": "ORD-1",
                "topbottom": "TOP",
                "colour": "BLACK",
                "unit": "UNIT-1",
            },
        )
        delivery = SimpleNamespace(
            id=12,
            job_no="ORD-1",
            topbottom="TOP",
            colour="BLACK",
            unit="UNIT-1",
            delivery_date=datetime(2026, 11, 19, tzinfo=datetime_timezone.utc),
        )
        detail = SimpleNamespace(id=34)
        bundle = SimpleNamespace(
            bdl_id=101,
            size="M",
            elastic_cutting_qty="4",
            len_cm="63",
        )
        with (
            patch("production_live_scan.views.ElasticDelivery.objects.filter") as delivery_filter,
            patch("production_live_scan.views.ElasticDeliveryDetails.objects.filter") as detail_filter,
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.filter") as bundle_filter,
        ):
            delivery_filter.return_value.order_by.return_value = [delivery]
            detail_filter.return_value.order_by.return_value = [detail]
            bundle_filter.return_value.order_by.return_value = [bundle]

            response = get_elastic_delivery_print(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["deliveries"][0]["delivery_id"], 12)
        self.assertEqual(
            response.data["deliveries"][0]["bundles"],
            [{"bdl_id": 101, "size": "M", "qty": "4", "len_cm": "63"}],
        )
        delivery_filter.assert_called_once_with(
            job_no="ORD-1",
            topbottom="TOP",
            colour="BLACK",
            unit="UNIT-1",
        )
        bundle_filter.assert_called_once_with(delivery=True, delivery_id__in=[34])


class ElasticPreviousCuttingTests(SimpleTestCase):
    def test_returns_zero_previous_values_when_no_history_exists(self):
        request = APIRequestFactory().get(
            "/elastic/previous/",
            {"order_no": "ORD-1", "topbottom": "TOP", "color": "BLACK"},
        )
        entries_query = MagicMock()
        entries_query.order_by.return_value = []
        with (
            patch("production_live_scan.views.Elastic_cutting_qty.objects.filter", return_value=entries_query),
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.filter") as details,
        ):
            response = elastic_previous_cutting(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            "previous_cutting_mtrs": "0",
            "previous_wastage_mtrs": "0",
            "prev_cut_qty_by_size": {},
        })
        details.assert_not_called()

    def test_returns_prior_estimates_wastage_and_size_cut_totals(self):
        request = APIRequestFactory().get(
            "/elastic/previous/",
            {
                "order_no": "ORD-1",
                "topbottom": "TOP",
                "color": "BLACK",
                "elastic_description": "Waist Elastic",
            },
        )
        entries_query = MagicMock()
        entries_query.filter.return_value.order_by.return_value = [
            SimpleNamespace(entry_no=1, estimate_mtrs="1.25", wastage="0.10"),
            SimpleNamespace(entry_no=2, estimate_mtrs="0.75", wastage="0.05"),
        ]
        with (
            patch("production_live_scan.views.Elastic_cutting_qty.objects.filter", return_value=entries_query),
            patch("production_live_scan.views.Elastic_cutting_qty_details.objects.filter") as details,
        ):
            details.return_value.values_list.return_value = [
                ("M", "4"),
                ("M", "6"),
                ("L", "3"),
            ]
            response = elastic_previous_cutting(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["previous_cutting_mtrs"], "2")
        self.assertEqual(response.data["previous_wastage_mtrs"], "0.15")
        self.assertEqual(response.data["prev_cut_qty_by_size"], {"m": "10", "l": "3"})


class StockSupplierTransferTests(TestCase):
    """Out supplier transfer from the Order Stock page (real DB rows)."""

    URL = "/production_live_scan/stock-supplier-transfer/"

    def setUp(self):
        from django.utils import timezone as dj_timezone

        from herofashion.models import User
        from production_master.models import Out_Supplier
        from qcapp.models import Unit

        from .models import Assembly_data, user_unit_permission

        self.now = dj_timezone.now()
        self.user = User.objects.create(username="transfer-user")
        self.unit2 = Unit.objects.create(name="unit-2")
        Unit.objects.create(name="unit-3")
        user_unit_permission.objects.create(user=self.user, app="live_app", unit=self.unit2)
        self.supplier = Out_Supplier.objects.create(supplier_name="ABC Prints", supplier_address="Tiruppur")

        def scan(bundle_id, unit, seq, pc="20"):
            return Assembly_data.objects.create(
                unit=unit, line=1, job_no="J1", tb_id=7, tb_name="Top", machine="M1", seq=seq,
                date=self.now, bundle_id=bundle_id, bdl_no=f"B{bundle_id}", mbud=f"MB{bundle_id}", size="M", size_id=4,
                color="Red", pc=pc, entry_date=self.now, lot="L1", emp_id="E1", allocate_id=0, emp_type="",
            )

        scan("101", 2, "Shoulder Join")
        scan("101", 2, "Side Seam", pc="25")
        scan("102", 2, "Shoulder Join")
        scan("201", 3, "Shoulder Join")

    def post(self, **overrides):
        payload = {
            "job_no": "J1", "tb_name": "Top", "color": "Red", "from_unit": 2,
            "supplier_id": self.supplier.id, "user_id": self.user.id,
            "bundles": [
                {"bundle_id": "101", "process": "Side Seam"},
                {"bundle_id": "102", "process": "Side Seam"},
            ],
        }
        payload.update(overrides)
        return self.client.post(self.URL, data=json.dumps(payload), content_type="application/json")

    def test_saves_one_row_per_bundle_from_its_latest_scan(self):
        from .models import Assembly_data, bundle_transfer, bundle_transfer_supplier

        res = self.post()

        self.assertEqual(res.status_code, 200, res.content)
        rows = {row.bundle_id: row for row in bundle_transfer_supplier.objects.all()}
        self.assertEqual(set(rows), {"101", "102"})
        row = rows["101"]
        self.assertEqual(
            (row.supplier_id, row.supplier_name, row.unit, row.job_no, row.tb_name, row.process),
            (self.supplier.id, "ABC Prints", 2, "J1", "Top", "Side Seam"),
        )
        self.assertEqual((row.bdl_no, row.size, row.color, row.pc, row.lot), ("B101", "M", "Red", "25", "L1"))
        self.assertEqual((row.tb_id, row.mbud, row.size_id), (7, "MB101", 4))
        self.assertFalse(row.status)
        # The bundles' unit 2 scan rows are marked supplier_transfer = 1; unit transfer data untouched.
        self.assertEqual(
            set(Assembly_data.objects.filter(supplier_transfer=True).values_list("bundle_id", "seq")),
            {("101", "Shoulder Join"), ("101", "Side Seam"), ("102", "Shoulder Join")},
        )
        self.assertFalse(Assembly_data.objects.filter(bundle_id="201", supplier_transfer=True).exists())
        self.assertEqual(bundle_transfer.objects.count(), 0)
        self.assertFalse(Assembly_data.objects.filter(unit_transfer=True).exists())

    def test_received_bundle_marks_its_latest_scan_row(self):
        from qcapp.models import Unit

        from .models import Assembly_data, bundle_transfer

        # Bundle 201 was scanned in unit 3 and transferred to unit 2, not scanned there yet.
        row = Assembly_data.objects.get(bundle_id="201")
        row.unit_transfer = True
        row.save()
        bundle_transfer.objects.create(
            unit=Unit.objects.get(name="unit-2").id, line=1, job_no="J1", tb_id=1, tb_name="Top", machine="M1",
            seq="Shoulder Join", date=self.now, bundle_id="201", bdl_no="B201", mbud="", size="M", size_id=1,
            color="Red", pc="20", entry_date=self.now, lot="L1",
        )

        res = self.post(bundles=[{"bundle_id": "201", "process": "Side Seam"}])

        self.assertEqual(res.status_code, 200, res.content)
        row.refresh_from_db()
        self.assertTrue(row.supplier_transfer)

    def test_rejects_bundle_already_with_supplier(self):
        from .models import bundle_transfer_supplier

        self.assertEqual(self.post().status_code, 200)
        res = self.post(bundles=[{"bundle_id": "101", "process": "Side Seam"}])

        self.assertEqual(res.status_code, 400)
        self.assertIn("already with an out supplier", res.json()["error"])
        self.assertEqual(bundle_transfer_supplier.objects.count(), 2)

    def test_returned_bundle_can_be_sent_again(self):
        from .models import bundle_transfer_supplier

        self.post()
        bundle_transfer_supplier.objects.update(status=True)

        res = self.post(bundles=[{"bundle_id": "101", "process": "Side Seam"}])

        self.assertEqual(res.status_code, 200, res.content)

    def test_rejects_unknown_supplier(self):
        res = self.post(supplier_id=99999)
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["error"], "Selected supplier was not found.")

    def test_rejects_bundle_of_other_unit(self):
        res = self.post(bundles=[{"bundle_id": "201", "process": "Side Seam"}])
        self.assertEqual(res.status_code, 400)
        self.assertIn("201", res.json()["error"])

    def test_rejects_user_without_unit_permission(self):
        from herofashion.models import User

        other = User.objects.create(username="no-permission")
        res = self.post(user_id=other.id)
        self.assertEqual(res.status_code, 403)

    def test_rejects_missing_process(self):
        res = self.post(bundles=[{"bundle_id": "101", "process": " "}])
        self.assertEqual(res.status_code, 400)

    def test_bundles_at_supplier_helper_ignores_returned_rows(self):
        from .models import bundle_transfer_supplier
        from .views import bundles_at_supplier

        self.post()
        bundle_transfer_supplier.objects.filter(bundle_id="102").update(status=True)

        self.assertEqual(bundles_at_supplier("J1", "Top", "Red"), {"101"})

    def test_unit_transfer_rejects_bundle_with_supplier(self):
        from qcapp.models import Line, Unit

        self.post()

        unit3 = Unit.objects.get(name="unit-3")
        line = Line.objects.create(unit=unit3, line_number=1)
        res = self.client.post(
            "/production_live_scan/stock-unit-transfer/",
            data=json.dumps({
                "job_no": "J1", "tb_name": "Top", "color": "Red", "from_unit": 2,
                "unit_id": unit3.id, "line_id": line.id, "bundle_ids": ["101"], "user_id": self.user.id,
            }),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("out supplier", res.json()["error"])

    def test_supplier_bundles_lists_order_rows_newest_first(self):
        from .models import bundle_transfer_supplier

        self.post(bundles=[{"bundle_id": "101", "process": "Side Seam"}])
        self.post(bundles=[{"bundle_id": "102", "process": "Neck Join"}])
        bundle_transfer_supplier.objects.filter(bundle_id="101").update(status=True)

        res = self.client.get(
            "/production_live_scan/stock-supplier-bundles/", {"job_no": "J1", "tb_name": "Top", "color": "Red"}
        )
        other = self.client.get(
            "/production_live_scan/stock-supplier-bundles/", {"job_no": "J1", "tb_name": "Top", "color": "Blue"}
        )
        everything = self.client.get("/production_live_scan/stock-supplier-bundles/")
        with_supplier = self.client.get("/production_live_scan/stock-supplier-bundles/", {"status": "with"})
        returned = self.client.get("/production_live_scan/stock-supplier-bundles/", {"status": "returned"})
        bad_status = self.client.get("/production_live_scan/stock-supplier-bundles/", {"status": "x"})

        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual([row["bundle_id"] for row in data], ["102", "101"])
        self.assertEqual(
            {key: data[0][key] for key in ("supplier_name", "unit", "process", "bdl_no", "size", "pc", "status")},
            {"supplier_name": "ABC Prints", "unit": 2, "process": "Neck Join", "bdl_no": "B102",
             "size": "M", "pc": "20", "status": False},
        )
        self.assertTrue(data[1]["status"])
        self.assertEqual(other.json(), [])
        self.assertEqual(
            {key: data[0][key] for key in ("job_no", "tb_name", "color")},
            {"job_no": "J1", "tb_name": "Top", "color": "Red"},
        )
        self.assertEqual(len(everything.json()), 2)
        self.assertEqual([row["bundle_id"] for row in with_supplier.json()], ["102"])
        self.assertEqual([row["bundle_id"] for row in returned.json()], ["101"])
        self.assertEqual(bad_status.status_code, 400)

    def test_unit_transfer_marks_unit_transfer_only(self):
        from qcapp.models import Line, Unit

        from .models import Assembly_data

        unit3 = Unit.objects.get(name="unit-3")
        line = Line.objects.create(unit=unit3, line_number=1)
        res = self.client.post(
            "/production_live_scan/stock-unit-transfer/",
            data=json.dumps({
                "job_no": "J1", "tb_name": "Top", "color": "Red", "from_unit": 2,
                "unit_id": unit3.id, "line_id": line.id, "bundle_ids": ["101"], "user_id": self.user.id,
            }),
            content_type="application/json",
        )

        self.assertEqual(res.status_code, 200, res.content)
        rows = Assembly_data.objects.filter(bundle_id="101")
        self.assertTrue(all(row.unit_transfer for row in rows))
        self.assertFalse(any(row.supplier_transfer for row in rows))
