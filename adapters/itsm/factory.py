import os
def get_itsm_adapter():
    p = os.getenv("ITSM_PROVIDER", "mock").lower()
    if p == "glpi":
        from adapters.itsm.glpi import GLPIAdapter; return GLPIAdapter()
    if p == "servicenow":
        from adapters.itsm.servicenow import ServiceNowAdapter; return ServiceNowAdapter()
    if p == "jira":
        from adapters.itsm.jira import JiraAdapter; return JiraAdapter()
    if p == "freshservice":
        from adapters.itsm.freshservice import FreshserviceAdapter; return FreshserviceAdapter()
    from adapters.itsm.mock import MockAdapter; return MockAdapter()
