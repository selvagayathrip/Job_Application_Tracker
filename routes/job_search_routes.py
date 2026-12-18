
import logging

from flask import Blueprint, request, jsonify

from extensions import cache
from api.services.job_search_service import JobSearchService

logger = logging.getLogger(__name__)

job_search_bp = Blueprint(
    "job_search",
    __name__,
    url_prefix="/api/jobs"
)


@job_search_bp.route("/search", methods=["GET"])
def search_jobs():

    keyword = request.args.get("q", "python")
    location = request.args.get("location", "india")

    cache_key = f"job_search:{keyword}:{location}"

    cached_jobs = cache.get(cache_key)

    if cached_jobs is not None:
        logger.info("Cache hit: %s", cache_key)
        return jsonify({
            "count": len(cached_jobs),
            "jobs": cached_jobs
        }), 200

    logger.info("Cache miss: fetching jobs from external API")

    try:
        jobs = JobSearchService.search_jobs(keyword, location)

        cache.set(cache_key, jobs, timeout=1800)

        logger.info("Jobs fetched and cached successfully")

        return jsonify({
            "count": len(jobs),
            "jobs": jobs
        }), 200

    except Exception as e:
        logger.exception("Job search failed")

        return jsonify({
            "error": str(e)
        }), 500
