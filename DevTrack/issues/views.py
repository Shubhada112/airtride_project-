import json
from pathlib import Path

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import CriticalIssue, Issue, LowPriorityIssue, Reporter

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTERS_FILE = BASE_DIR / "reporters.json"
ISSUES_FILE = BASE_DIR / "issues.json"


def read_records(file_path):
    if not file_path.exists():
        return []
    with open(file_path, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []


def write_records(file_path, records):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=2)


def parse_body(request):
    try:
        return json.loads(request.body)
    except (TypeError, json.JSONDecodeError):
        return None


@csrf_exempt
def reporters_api(request):
    if request.method == "POST":
        data = parse_body(request)
        if data is None:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)

        try:
            reporter = Reporter(
                id=data["id"],
                name=data["name"],
                email=data["email"],
                team=data["team"],
            )
            reporter.validate()
        except KeyError as exc:
            return JsonResponse({"error": f"Missing field: {exc.args[0]}"}, status=400)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        reporters = read_records(REPORTERS_FILE)
        reporters.append(reporter.to_dict())
        write_records(REPORTERS_FILE, reporters)
        return JsonResponse(reporter.to_dict(), status=201)

    if request.method == "GET":
        reporters = read_records(REPORTERS_FILE)
        reporter_id = request.GET.get("id")
        if reporter_id is None:
            return JsonResponse(reporters, safe=False, status=200)

        try:
            reporter_id = int(reporter_id)
        except ValueError:
            return JsonResponse({"error": "Invalid reporter id"}, status=400)

        for reporter in reporters:
            if reporter["id"] == reporter_id:
                return JsonResponse(reporter, status=200)
        return JsonResponse({"error": "Reporter not found"}, status=404)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def issues_api(request):
    if request.method == "POST":
        data = parse_body(request)
        if data is None:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)

        try:
            if data["priority"] == "critical":
                issue = CriticalIssue(
                    id=data["id"],
                    title=data["title"],
                    description=data["description"],
                    status=data["status"],
                    priority=data["priority"],
                    reporter_id=data["reporter_id"],
                )
            elif data["priority"] == "low":
                issue = LowPriorityIssue(
                    id=data["id"],
                    title=data["title"],
                    description=data["description"],
                    status=data["status"],
                    priority=data["priority"],
                    reporter_id=data["reporter_id"],
                )
            else:
                issue = Issue(
                    id=data["id"],
                    title=data["title"],
                    description=data["description"],
                    status=data["status"],
                    priority=data["priority"],
                    reporter_id=data["reporter_id"],
                )
            issue.validate()
        except KeyError as exc:
            return JsonResponse({"error": f"Missing field: {exc.args[0]}"}, status=400)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        issues = read_records(ISSUES_FILE)
        issues.append(issue.to_dict())
        write_records(ISSUES_FILE, issues)

        response_data = issue.to_dict()
        response_data["message"] = issue.describe()
        return JsonResponse(response_data, status=201)

    if request.method == "GET":
        issues = read_records(ISSUES_FILE)
        issue_id = request.GET.get("id")
        status = request.GET.get("status")

        if issue_id:
            try:
                issue_id = int(issue_id)
            except ValueError:
                return JsonResponse({"error": "Invalid issue id"}, status=400)

            for issue in issues:
                if issue["id"] == issue_id:
                    return JsonResponse(issue, status=200)
            return JsonResponse({"error": "Issue not found"}, status=404)

        if status:
            filtered_issues = [issue for issue in issues if issue["status"] == status]
            return JsonResponse(filtered_issues, safe=False, status=200)

        return JsonResponse(issues, safe=False, status=200)

    return JsonResponse({"error": "Method not allowed"}, status=405)
