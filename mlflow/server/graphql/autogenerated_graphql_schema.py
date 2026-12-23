# GENERATED FILE. PLEASE DON'T MODIFY.
# Run uv run ./dev/proto_to_graphql/code_generator.py to regenerate.
from enum import Enum
from typing import Annotated

import strawberry

import mlflow
from mlflow.server.graphql.graphql_custom_scalars import LongString
from mlflow.server.graphql.graphql_errors import ApiError
from mlflow.server.graphql.graphql_utils import MiddlewareExtension, input_to_dict
from mlflow.utils.proto_json_utils import parse_dict


@strawberry.enum
class MlflowDeploymentJobConnectionState(Enum):
    DEPLOYMENT_JOB_CONNECTION_STATE_UNSPECIFIED = 0
    NOT_SET_UP = 1
    CONNECTED = 2
    NOT_FOUND = 3
    REQUIRED_PARAMETERS_CHANGED = 4


@strawberry.enum
class MlflowModelVersionDeploymentJobStateDeploymentJobRunState(Enum):
    DEPLOYMENT_JOB_RUN_STATE_UNSPECIFIED = 0
    NO_VALID_DEPLOYMENT_JOB_FOUND = 1
    RUNNING = 2
    SUCCEEDED = 3
    FAILED = 4
    PENDING = 5
    APPROVAL = 6


@strawberry.enum
class MlflowModelVersionStatus(Enum):
    PENDING_REGISTRATION = 1
    FAILED_REGISTRATION = 2
    READY = 3


@strawberry.enum
class MlflowRunStatus(Enum):
    RUNNING = 1
    SCHEDULED = 2
    FINISHED = 3
    FAILED = 4
    KILLED = 5


@strawberry.enum
class MlflowViewType(Enum):
    ACTIVE_ONLY = 1
    DELETED_ONLY = 2
    ALL = 3


@strawberry.type
class MlflowModelVersionDeploymentJobState:
    job_id: str | None
    run_id: str | None
    job_state: MlflowDeploymentJobConnectionState | None
    run_state: MlflowModelVersionDeploymentJobStateDeploymentJobRunState | None
    current_task_name: str | None


@strawberry.type
class MlflowModelMetric:
    key: str | None
    value: float | None
    timestamp: LongString | None
    step: LongString | None
    dataset_name: str | None
    dataset_digest: str | None
    model_id: str | None
    run_id: str | None


@strawberry.type
class MlflowModelParam:
    name: str | None
    value: str | None


@strawberry.type
class MlflowModelVersionTag:
    key: str | None
    value: str | None


@strawberry.type
class MlflowModelVersion:
    name: str | None
    version: str | None
    creation_timestamp: LongString | None
    last_updated_timestamp: LongString | None
    user_id: str | None
    current_stage: str | None
    description: str | None
    source: str | None
    run_id: str | None
    status: MlflowModelVersionStatus | None
    status_message: str | None
    tags: list[MlflowModelVersionTag] | None
    run_link: str | None
    aliases: list[str | None] | None
    model_id: str | None
    model_params: list[MlflowModelParam] | None
    model_metrics: list[MlflowModelMetric] | None
    deployment_job_state: MlflowModelVersionDeploymentJobState | None


@strawberry.type
class MlflowSearchModelVersionsResponse:
    model_versions: list[MlflowModelVersion] | None
    next_page_token: str | None
    apiError: ApiError | None


@strawberry.type
class MlflowDatasetSummary:
    experiment_id: str | None
    name: str | None
    digest: str | None
    context: str | None


@strawberry.type
class MlflowSearchDatasetsResponse:
    dataset_summaries: list[MlflowDatasetSummary] | None
    apiError: ApiError | None


@strawberry.type
class MlflowMetricWithRunId:
    key: str | None
    value: float | None
    timestamp: LongString | None
    step: LongString | None
    run_id: str | None


@strawberry.type
class MlflowGetMetricHistoryBulkIntervalResponse:
    metrics: list[MlflowMetricWithRunId] | None
    apiError: ApiError | None


@strawberry.type
class MlflowFileInfo:
    path: str | None
    is_dir: bool | None
    file_size: LongString | None


@strawberry.type
class MlflowListArtifactsResponse:
    root_uri: str | None
    files: list[MlflowFileInfo] | None
    next_page_token: str | None
    apiError: ApiError | None


@strawberry.type
class MlflowModelOutput:
    model_id: str | None
    step: LongString | None


@strawberry.type
class MlflowRunOutputs:
    model_outputs: list[MlflowModelOutput] | None


@strawberry.type
class MlflowModelInput:
    model_id: str | None


@strawberry.type
class MlflowDataset:
    name: str | None
    digest: str | None
    source_type: str | None
    source: str | None
    schema: str | None
    profile: str | None


@strawberry.type
class MlflowInputTag:
    key: str | None
    value: str | None


@strawberry.type
class MlflowDatasetInput:
    tags: list[MlflowInputTag] | None
    dataset: MlflowDataset | None


@strawberry.type
class MlflowRunInputs:
    dataset_inputs: list[MlflowDatasetInput] | None
    model_inputs: list[MlflowModelInput] | None


@strawberry.type
class MlflowRunTag:
    key: str | None
    value: str | None


@strawberry.type
class MlflowParam:
    key: str | None
    value: str | None


@strawberry.type
class MlflowMetric:
    key: str | None
    value: float | None
    timestamp: LongString | None
    step: LongString | None
    dataset_name: str | None
    dataset_digest: str | None
    model_id: str | None
    run_id: str | None


@strawberry.type
class MlflowRunData:
    metrics: list[Annotated["MlflowMetricExtension", strawberry.lazy("mlflow.server.graphql.graphql_schema_extensions")]] | None
    params: list[MlflowParam] | None
    tags: list[MlflowRunTag] | None


@strawberry.type
class MlflowRunInfo:
    run_id: str | None
    run_uuid: str | None
    run_name: str | None
    experiment_id: str | None
    user_id: str | None
    status: MlflowRunStatus | None
    start_time: LongString | None
    end_time: LongString | None
    artifact_uri: str | None
    lifecycle_stage: str | None


@strawberry.type
class MlflowRun:
    info: MlflowRunInfo | None
    data: MlflowRunData | None
    inputs: MlflowRunInputs | None
    outputs: MlflowRunOutputs | None


@strawberry.type
class MlflowSearchRunsResponse:
    runs: list[Annotated["MlflowRunExtension", strawberry.lazy("mlflow.server.graphql.graphql_schema_extensions")]] | None
    next_page_token: str | None
    apiError: ApiError | None


@strawberry.type
class MlflowGetRunResponse:
    run: Annotated["MlflowRunExtension", strawberry.lazy("mlflow.server.graphql.graphql_schema_extensions")] | None
    apiError: ApiError | None


@strawberry.type
class MlflowExperimentTag:
    key: str | None
    value: str | None


@strawberry.type
class MlflowExperiment:
    experiment_id: str | None
    name: str | None
    artifact_location: str | None
    lifecycle_stage: str | None
    last_update_time: LongString | None
    creation_time: LongString | None
    tags: list[MlflowExperimentTag] | None
    effective_trace_archival_retention: str | None
    workspace: str | None


@strawberry.type
class MlflowGetExperimentResponse:
    experiment: MlflowExperiment | None
    apiError: ApiError | None


@strawberry.input
class MlflowSearchModelVersionsInput:
    filter: str | None = None
    max_results: LongString | None = None
    order_by: list[str | None] | None = None
    page_token: str | None = None


@strawberry.input
class MlflowSearchDatasetsInput:
    experiment_ids: list[str | None] | None = None


@strawberry.input
class MlflowGetMetricHistoryBulkIntervalInput:
    run_ids: list[str | None] | None = None
    metric_key: str | None = None
    start_step: int | None = None
    end_step: int | None = None
    max_results: int | None = None


@strawberry.input
class MlflowListArtifactsInput:
    run_id: str | None = None
    run_uuid: str | None = None
    path: str | None = None
    page_token: str | None = None


@strawberry.input
class MlflowSearchRunsInput:
    experiment_ids: list[str | None] | None = None
    filter: str | None = None
    run_view_type: MlflowViewType | None = None
    max_results: int | None = None
    order_by: list[str | None] | None = None
    page_token: str | None = None


@strawberry.input
class MlflowGetRunInput:
    run_id: str | None = None
    run_uuid: str | None = None


@strawberry.input
class MlflowGetExperimentInput:
    experiment_id: str | None = None


@strawberry.type
class QueryType:
    @strawberry.field(extensions=[MiddlewareExtension()])
    def mlflow_get_experiment(self, input: MlflowGetExperimentInput | None = None) -> MlflowGetExperimentResponse | None:
        input_dict = input_to_dict(input)
        request_message = mlflow.protos.service_pb2.GetExperiment()
        parse_dict(input_dict, request_message)
        return mlflow.server.handlers.get_experiment_impl(request_message)

    @strawberry.field(extensions=[MiddlewareExtension()])
    def mlflow_get_metric_history_bulk_interval(self, input: MlflowGetMetricHistoryBulkIntervalInput | None = None) -> MlflowGetMetricHistoryBulkIntervalResponse | None:
        input_dict = input_to_dict(input)
        request_message = mlflow.protos.service_pb2.GetMetricHistoryBulkInterval()
        parse_dict(input_dict, request_message)
        return mlflow.server.handlers.get_metric_history_bulk_interval_impl(request_message)

    @strawberry.field(extensions=[MiddlewareExtension()])
    def mlflow_get_run(self, input: MlflowGetRunInput | None = None) -> MlflowGetRunResponse | None:
        input_dict = input_to_dict(input)
        request_message = mlflow.protos.service_pb2.GetRun()
        parse_dict(input_dict, request_message)
        return mlflow.server.handlers.get_run_impl(request_message)

    @strawberry.field(extensions=[MiddlewareExtension()])
    def mlflow_list_artifacts(self, input: MlflowListArtifactsInput | None = None) -> MlflowListArtifactsResponse | None:
        input_dict = input_to_dict(input)
        request_message = mlflow.protos.service_pb2.ListArtifacts()
        parse_dict(input_dict, request_message)
        return mlflow.server.handlers.list_artifacts_impl(request_message)

    @strawberry.field(extensions=[MiddlewareExtension()])
    def mlflow_search_model_versions(self, input: MlflowSearchModelVersionsInput | None = None) -> MlflowSearchModelVersionsResponse | None:
        input_dict = input_to_dict(input)
        request_message = mlflow.protos.model_registry_pb2.SearchModelVersions()
        parse_dict(input_dict, request_message)
        return mlflow.server.handlers.search_model_versions_impl(request_message)


@strawberry.type
class MutationType:
    @strawberry.mutation(extensions=[MiddlewareExtension()])
    def mlflow_search_datasets(self, input: MlflowSearchDatasetsInput | None = None) -> MlflowSearchDatasetsResponse | None:
        input_dict = input_to_dict(input)
        request_message = mlflow.protos.service_pb2.SearchDatasets()
        parse_dict(input_dict, request_message)
        return mlflow.server.handlers.search_datasets_impl(request_message)

    @strawberry.mutation(extensions=[MiddlewareExtension()])
    def mlflow_search_runs(self, input: MlflowSearchRunsInput | None = None) -> MlflowSearchRunsResponse | None:
        input_dict = input_to_dict(input)
        request_message = mlflow.protos.service_pb2.SearchRuns()
        parse_dict(input_dict, request_message)
        return mlflow.server.handlers.search_runs_impl(request_message)
