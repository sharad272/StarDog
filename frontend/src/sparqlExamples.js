const NS = "http://example.org/dell-assets#";

export const SPARQL_EXAMPLES = [
  {
    label: "1. Applications running on SRV-001 (server001)",
    query: `PREFIX dell: <${NS}>

SELECT ?application ?applicationName ?server ?serverId ?serverModel
WHERE {
    ?application a dell:DellApplication ;
                 dell:applicationName ?applicationName ;
                 dell:runsOn ?server .
    ?server a dell:DellServer ;
            dell:serverId ?serverId ;
            dell:serverModel ?serverModel .
    FILTER(?server = dell:server001)
}
ORDER BY ?applicationName`,
  },
  {
    label: "2. Owner of app001",
    query: `PREFIX dell: <${NS}>

SELECT ?owner ?ownerName ?department ?asset ?assetName
WHERE {
    ?owner a dell:Owner ;
           dell:ownerName ?ownerName ;
           dell:ownerDepartment ?department ;
           dell:owns ?asset .
    ?asset dell:applicationName ?assetName .
    FILTER(?asset = dell:app001)
}`,
  },
  {
    label: "3. Databases hosted on Dell servers",
    query: `PREFIX dell: <${NS}>

SELECT ?database ?databaseName ?databaseType ?server ?serverId ?serverModel
WHERE {
    ?database a dell:DellDatabase ;
              dell:databaseName ?databaseName ;
              dell:databaseType ?databaseType ;
              dell:hostedOn ?server .
    ?server a dell:DellServer ;
            dell:serverId ?serverId ;
            dell:serverModel ?serverModel .
}
ORDER BY ?serverId ?databaseName`,
  },
  {
    label: "4. Impact analysis if server001 fails",
    query: `PREFIX dell: <${NS}>

SELECT ?application ?applicationName ?server ?serverId ?impactedDatabase ?databaseName
WHERE {
    ?application a dell:DellApplication ;
                 dell:applicationName ?applicationName ;
                 dell:runsOn ?server .
    ?server a dell:DellServer ;
            dell:serverId ?serverId .
    FILTER(?server = dell:server001)
    OPTIONAL {
        ?application dell:uses ?impactedDatabase .
        ?impactedDatabase dell:databaseName ?databaseName .
    }
}
ORDER BY ?applicationName`,
  },
  {
    label: "5. Assets connected to network001",
    query: `PREFIX dell: <${NS}>

SELECT ?server ?serverId ?serverModel ?network ?networkName ?subnet ?application ?appName
WHERE {
    ?server a dell:DellServer ;
            dell:serverId ?serverId ;
            dell:serverModel ?serverModel ;
            dell:connectedTo ?network .
    ?network a dell:DellNetwork ;
             dell:networkName ?networkName ;
             dell:networkSubnet ?subnet .
    FILTER(?network = dell:network001)
    OPTIONAL {
        ?application dell:runsOn ?server .
        ?application dell:applicationName ?appName .
    }
}
ORDER BY ?serverId`,
  },
  {
    label: "6. Complete asset inventory",
    query: `PREFIX dell: <${NS}>

SELECT ?assetType ?assetId ?name ?status
WHERE {
    { ?asset a dell:DellServer . BIND("Server" AS ?assetType) ?asset dell:serverId ?assetId . OPTIONAL { ?asset dell:serverModel ?name } }
    UNION
    { ?asset a dell:DellApplication . BIND("Application" AS ?assetType) ?asset dell:applicationName ?name . BIND(?name AS ?assetId) }
    UNION
    { ?asset a dell:DellDatabase . BIND("Database" AS ?assetType) ?asset dell:databaseName ?name . BIND(?name AS ?assetId) }
    UNION
    { ?asset a dell:DellNetwork . BIND("Network" AS ?assetType) ?asset dell:networkName ?name . BIND(?name AS ?assetId) }
    OPTIONAL { ?asset dell:status ?status }
}
ORDER BY ?assetType ?assetId`,
  },
  {
    label: "7. Full graph (CONSTRUCT)",
    query: `PREFIX dell: <${NS}>

CONSTRUCT { ?s ?p ?o }
WHERE {
    ?s ?p ?o .
    FILTER(!isBlank(?s) && !isBlank(?o))
}
LIMIT 200`,
  },
];

export const SUGGESTED_QUESTIONS = [
  "Which applications are running on server SRV-001?",
  "Who owns the ERP application?",
  "Which databases are hosted on Dell servers?",
  "What gets impacted if server SRV-001 fails?",
  "What is connected to the Production Network?",
];
