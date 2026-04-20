import json
import tempfile
import unittest
from pathlib import Path

from ntd_tiem_nang_service.classifier import build_classifier
from ntd_tiem_nang_service.config import Settings


class LeadClassifierTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_dir = Path(self.temp_dir.name)

        runtime_path = self.base_dir / "customer_data.json"
        reference_path = self.base_dir / "final_customer_data.json"

        runtime_path.write_text("[]", encoding="utf-8")
        reference_path.write_text(
            json.dumps(
                [
                    {
                        "text": "Tôi cần tuyển nhân viên kế toán",
                        "is_potential_customer": True,
                        "source": "seed",
                    },
                    {
                        "text": "Mình không có nhu cầu. Cảm ơn.",
                        "is_potential_customer": False,
                        "source": "seed",
                    },
                ],
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        self.settings = Settings(
            base_dir=self.base_dir,
            runtime_data_path=runtime_path,
            reference_data_path=reference_path,
            enable_openai_fallback=False,
            openai_api_key=None,
        )
        self.classifier = build_classifier(self.settings)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_reference_lookup_has_priority(self) -> None:
        result = self.classifier.classify("Tôi cần tuyển nhân viên kế toán")
        self.assertTrue(result.is_potential_customer)
        self.assertEqual(result.source, "reference_dataset")
        self.assertTrue(result.cached)

    def test_explicit_rejection_is_false(self) -> None:
        result = self.classifier.classify("Hiện tại bên anh không có nhu cầu tuyển dụng nhé.")
        self.assertFalse(result.is_potential_customer)
        self.assertEqual(result.source, "rules")

    def test_job_title_only_is_true(self) -> None:
        result = self.classifier.classify("kế toán thuế")
        self.assertTrue(result.is_potential_customer)

    def test_service_question_is_true(self) -> None:
        result = self.classifier.classify("Có gói đăng tin miễn phí không em?")
        self.assertTrue(result.is_potential_customer)

    def test_future_interest_with_contact_is_true(self) -> None:
        result = self.classifier.classify(
            "Hiện tại chưa cần gấp, em để lại thông tin giúp anh nhé.",
        )
        self.assertTrue(result.is_potential_customer)

    def test_candidate_message_is_false(self) -> None:
        result = self.classifier.classify("Mình đang tìm việc chứ không tuyển người.")
        self.assertFalse(result.is_potential_customer)


if __name__ == "__main__":
    unittest.main()
