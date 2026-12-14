"""Validation, cumulative calculations, and report text generation."""

from datetime import datetime

from core.config import (
    PROJECT_NAME,
    START_POINT,
    END_POINT,
    FIELD_ENGINEER,
    TOTAL_PROJECT,
)
from core.calculations import (
    calculate_duration,
    format_duration,
    non_negative_float,
    non_negative_int,
    percentage,
)


def generate_report(current_data, inputs, report_datetime=None, pipeline_name=None):
    """
    Validate one reporting interval and return:
        report_text, updated_data

    This function does not modify current_data and has no Kivy dependencies.
    """
    report_datetime = report_datetime or datetime.now()
    pipeline_name = pipeline_name or "Main Gas Line"

    # Project information
    try:
        segment_length = float(inputs["segment_length"])
        total_anodes = int(inputs["total_anodes"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Enter a valid segment length and total number of anodes.")

    if segment_length <= 0 or total_anodes <= 0:
        raise ValueError("Enter a valid segment length and total anodes.")

    # Survey interval values
    total_hour = non_negative_float(inputs.get("total_hour"), "ROV survey distance")
    # One entered distance updates both project-wide and pipeline-specific progress.
    segment_hour = total_hour

    # Anode interval values
    direct_hour = non_negative_int(inputs.get("direct"), "Direct measurement")
    direct_not_identified_hour = non_negative_int(
        inputs.get("direct_not_identified"), "Direct not identified"
    )
    indirect_hour = non_negative_int(inputs.get("indirect"), "Indirect measurement")
    indirect_not_identified_hour = non_negative_int(
        inputs.get("indirect_not_identified"), "Indirect not identified"
    )

    # Survey operation time
    start_time = str(inputs.get("start_time", "")).strip()
    end_time = str(inputs.get("end_time", "")).strip()

    if not start_time or not end_time:
        raise ValueError("Enter both survey start time and end time.")

    operation_minutes = calculate_duration(start_time, end_time)

    # Recovery time
    recovery_hours = non_negative_int(inputs.get("recovery_hours"), "Recovery hours")
    recovery_minutes = non_negative_int(inputs.get("recovery_minutes"), "Recovery minutes")

    if recovery_minutes > 59:
        raise ValueError("Recovery minutes must be between 0 and 59.")

    total_recovery_minutes = recovery_hours * 60 + recovery_minutes
    if total_recovery_minutes >= operation_minutes:
        raise ValueError("Recovery duration must be less than total operation time.")

    net_survey_minutes = operation_minutes - total_recovery_minutes
    net_survey_hours = net_survey_minutes / 60.0
    speed = total_hour / net_survey_hours

    # Cumulative survey progress
    new_total = float(current_data["total_survey"]) + total_hour
    new_segment = float(current_data["segment_survey"]) + segment_hour

    if new_total > TOTAL_PROJECT:
        raise ValueError("Survey exceeds total project length.")
    if new_segment > segment_length:
        raise ValueError("Survey exceeds segment length.")

    # Cumulative anode progress
    new_direct = int(current_data["direct"]) + direct_hour
    new_indirect = int(current_data["indirect"]) + indirect_hour
    new_direct_not_identified = (
        int(current_data["direct_not_identified"]) + direct_not_identified_hour
    )
    new_indirect_not_identified = (
        int(current_data["indirect_not_identified"]) + indirect_not_identified_hour
    )

    identified = new_direct + new_indirect
    not_identified = new_direct_not_identified + new_indirect_not_identified
    total_accounted = identified + not_identified

    if total_accounted > total_anodes:
        raise ValueError(
            "Total identified and unidentified anodes exceed total anodes."
        )

    # Identification percentages
    direct_total = new_direct + new_direct_not_identified
    direct_identified_pct = percentage(new_direct, direct_total)
    direct_not_identified_pct = percentage(new_direct_not_identified, direct_total)

    indirect_total = new_indirect + new_indirect_not_identified
    indirect_identified_pct = percentage(new_indirect, indirect_total)
    indirect_not_identified_pct = percentage(
        new_indirect_not_identified, indirect_total
    )

    overall_identified_pct = percentage(identified, total_accounted)
    overall_not_identified_pct = percentage(not_identified, total_accounted)

    # Description
    description_parts = []
    user_description = str(inputs.get("description", "")).strip()
    if user_description:
        description_parts.append(user_description)

    if total_recovery_minutes > 0:
        recovery_text = format_duration(total_recovery_minutes)
        description_parts.append(f"ROV was recovered for {recovery_text}.")

    description = (
        "\n\n".join(description_parts)
        if description_parts
        else "No additional description."
    )

    # Survey progress
    total_pct = percentage(new_total, TOTAL_PROJECT)
    total_remaining = TOTAL_PROJECT - new_total
    segment_pct = percentage(new_segment, segment_length)
    segment_remaining = segment_length - new_segment
    anode_remaining = total_anodes - total_accounted

    speed_report = f"""📌 Average Survey Speed: {speed:.3f} km/h
🔹 ROV survey during this interval: {total_hour:.3f} km
🔹 Start time: {start_time}
🔹 End time: {end_time}
🔹 Total operation time: {format_duration(operation_minutes)}
🔹 ROV recovery duration: {format_duration(total_recovery_minutes)}
🔹 Net survey time: {format_duration(net_survey_minutes)}"""

    anode_report = f"""✅ Anode Measurement in {pipeline_name} from {START_POINT} to {END_POINT}: Approximately {total_anodes} QTY

📌 Overall Anode Identification:
🔹 Identified: {identified} QTY ({overall_identified_pct:.2f}%)
🔹 Not Identified: {not_identified} QTY ({overall_not_identified_pct:.2f}%)
🔹 Remaining Unaccounted: {anode_remaining} QTY

-------------------------------------------------------------------------------------------------------------------

✅ Contact Anode Measurement:

🔹 Contact Identified: {new_direct} QTY ({direct_identified_pct:.2f}%)
🔹 Contact Not Identified: {new_direct_not_identified} QTY ({direct_not_identified_pct:.2f}%)

-------------------------------------------------------------------------------------------------------------------

✅ Non-Contact Anode Measurement:

🔹 Non-Contact Identified: {new_indirect} QTY ({indirect_identified_pct:.2f}%)
🔹 Non-Contact Not Identified: {new_indirect_not_identified} QTY ({indirect_not_identified_pct:.2f}%)"""

    report = f"""Date: {report_datetime.strftime("%d-%b-%Y").upper()}


💥 {PROJECT_NAME} 💥

📎 Total ROV survey progress: {total_pct:.2f}%
📎 Total ROV survey completed: {new_total:.2f} km of {TOTAL_PROJECT:,.0f} km
📎 Total ROV survey remaining: {total_remaining:.2f} km of {TOTAL_PROJECT:,.0f} km
-------------------------------------------------------------------------------------------------------------------
⭐ ROV survey of {pipeline_name} from {START_POINT} to {END_POINT}: {segment_length:.2f} km
🔹 Segment ROV survey progress: {segment_pct:.2f}%
🔹 Segment ROV survey length: {new_segment:.2f} km
🔹 Segment ROV survey remaining: {segment_remaining:.2f} km
-------------------------------------------------------------------------------------------------------------------
{speed_report}
-------------------------------------------------------------------------------------------------------------------
{anode_report}
-------------------------------------------------------------------------------------------------------------------
📌 Description:
{description}

-------------------------------------------------------------------------------------------------
Field Eng.: {FIELD_ENGINEER}"""

    updated_data = dict(current_data)
    updated_data.update({
        "total_survey": new_total,
        "segment_survey": new_segment,
        "direct": new_direct,
        "indirect": new_indirect,
        "direct_not_identified": new_direct_not_identified,
        "indirect_not_identified": new_indirect_not_identified,
        "segment_length": segment_length,
        "total_anodes": total_anodes,
        "last_report_time": report_datetime.isoformat(),
        "last_interval_speed": speed,
        "last_interval_hours": net_survey_hours,
        "last_interval_distance": total_hour,
    })

    return report, updated_data
